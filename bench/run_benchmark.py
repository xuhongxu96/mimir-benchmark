#!/usr/bin/env python3

import argparse
import hashlib
import json
import re
import os
import subprocess
import sys
import tempfile
from datetime import datetime
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple

__location__ = os.path.realpath(
    os.path.join(os.getcwd(), os.path.dirname(__file__)))

# Where the reducer wrapper scripts live. Overridable so a test can substitute stub
# reducers: the real ones need the docker image and the built jars, which a unit test
# has neither of.
BINARIES_DIR = os.environ.get(
    "PERSES_BINARIES_DIR", os.path.join(__location__, "binaries"))

INSTALLS = {
    "perses": "update_perses.sh",
    "hdd": "update_perses.sh",
    "creduce": "update_creduce.sh",
    "chisel": "update_chisel.sh",
    "perses-token-replacement": "update_atn_perses_main.sh",
    "perses-token-pattern": "update_atn_perses_main.sh",
    "atn-fine-tuning": "update_atn_perses_main.sh",
}

REDUCERS = {
    "perses": "run_perses.sh",
    "hdd": "run_hdd.sh",
    "perses-fix": "run_perses_fix.sh",
    "hdd-fix": "run_hdd_fix.sh",
    "creduce": "run_creduce.sh",
    "delta": "run_delta.sh",
    "chisel": "run_chisel.sh",
    "atn-fine-tuning": "run_atn_fine_tuning.sh",
}

# The jar each wrapper runs, for the reducers that are one.
REDUCER_JARS = {
    "perses": "perses_deploy.jar",
    "hdd": "perses_deploy.jar",
    "perses-fix": "perses_deploy.jar",
    "hdd-fix": "perses_deploy.jar",
    "atn-fine-tuning": "atn_perses_main_deploy.jar",
}


def binary(script_name: str) -> str:
    return os.path.join(BINARIES_DIR, script_name)


def reducer_script(reducer: str) -> str:
    return binary(REDUCERS[reducer])


def install_script(reducer: str) -> str:
    return binary(INSTALLS[reducer])


def parse_arguments():
    parser = argparse.ArgumentParser(description="Runs the benchmark and output results in JSON")
    parser.add_argument("-b", "--benchmarks", nargs='+', default=[],
                        help="Run the specified benchmark(s), separated by spaces if more than one.")
    parser.add_argument("-i", "--iterations", type=int, default=1,
                        help="Repeat the benchmark for the number of times specified")
    parser.add_argument("--start-iter", type=int, default=0,
                        help="The iteration to start. "
                             "For example, if i = 3, and start-iter is 1,"
                             "it will only run the experiments twice: 1st and 2nd. "
                             "0-th iteration will be skipped."
                             "This is useful for parallel execution.")
    parser.add_argument("-ss", "--show-subprocess", action="store_true", default=False,
                        help="Show all pipe stdout and stderr")
    parser.add_argument("-r", "--reducers", nargs='+', default=[],
                        help="Specify reducers for benchmarking. Separate them with space. "
                             "To view supported reducers, '--list-reducers'")
    parser.add_argument("-lr", "--list-reducers", action="store_true", default=False,
                        help="Show currently supported reducers")
    parser.add_argument("-mp", "--memory-profiler", action="store_true", default=False,
                        help="Enable Perses memory profiler with -Xlog")
    parser.add_argument("-o", "--output-dir", default=None, type=str,
                        help="Export benchmark results to a specified directory. "
                             "The default is to save results to the benchmark_results folder.")
    parser.add_argument("--exp-name", default=None,
                        help="Name of the experiment, recorded in every report.")
    return parser.parse_args()


@dataclass
class Parameter:
    # Default field values
    benchmark_target: List[str]
    reducers: List[str]
    show_subprocess: bool
    iterations: int
    start_iter: int
    list_reducers: bool
    memory_profiler: bool
    output_dir: str

    def __post_init__(self):
        # Listing reducers is an info query; answer it before requiring a benchmark.
        if self.list_reducers:
            self.display_supported_reducers()
        self.validate()

    def display_supported_reducers(self):
        available_reducers = '\n\t'.join(list(REDUCERS.keys()))
        print(f"Currently supported reducers include : \n\t{available_reducers}")
        exit(0)

    def validate(self):
        # validate parameters
        # benchmark_target
        if not self.benchmark_target:
            raise Exception('Error: No Benchmark(s)')
        for benchmark_name in self.benchmark_target:
            folder_path = os.path.join(__location__, benchmark_name)
            if not os.path.exists(folder_path):
                raise Exception(f'Error: Folder path not found: {folder_path}')
        # iterations
        if self.iterations < 1:
            raise Exception('Error: Invalid ITERATIONS value')
        if self.start_iter < 0:
            raise Exception('Error: Invalid start-iter value')
        if self.start_iter >= self.iterations:
            raise Exception('Error: Invalid pair of ITERATIONS and start-iter')
        # reducers
        if not self.reducers:
            raise Exception('Error: No reducers detected')
        if len(self.reducers) != len(set(self.reducers)):
            raise Exception('Error: Duplicated reducers detected')
        for reducer in self.reducers:
            if reducer not in REDUCERS:
                raise Exception(f'Error: Unknown reducer: {reducer}')
        # output directory
        if self.output_dir:
            self.output_dir = os.path.abspath(self.output_dir)
            if not os.path.exists(self.output_dir):
                os.makedirs(self.output_dir)
        else:
            general_result_dir = "benchmark_results"
            general_result_subdir = f"benchmark_{datetime.now().strftime('%Y%m%d-%H%M%S')}"
            self.output_dir = os.path.join(__location__, general_result_dir, general_result_subdir)
            os.makedirs(self.output_dir)


def load_token_counter(subprocess_flag: bool):
    print("Loading token counter ...")
    pipe = None if subprocess_flag else subprocess.DEVNULL
    proc = subprocess.run(
        [binary("update_token_counter.sh")],
        check=False,
        stdout=pipe,
        stderr=pipe,
        )   
    return proc.returncode


def load_reducers(reducer_list: List[str], subprocess_flag: bool):
    print("Loading reducer programs ...")
    ret_code = 0
    for reducer in reducer_list:
        if reducer in INSTALLS:
            pipe = None if subprocess_flag else subprocess.DEVNULL
            proc = subprocess.run(
                [install_script(reducer)],
                check=False,
                stdout=pipe,
                stderr=pipe)
            ret_code = ret_code or proc.returncode
    return ret_code


def extract_info_properties(benchmark_name: str, benchmark_root_dir: str) -> Tuple[str, str]:
    """Extract script file and source file from a benchmark folder"""
    info_dict = dict()

    # validate info.properties path
    info_properties_path = os.path.join(benchmark_root_dir, benchmark_name, "info.properties")
    if not os.path.exists(info_properties_path):
        raise Exception(f'Error: info.properties not found: {os.getcwd()}/{info_properties_path}')

    with open(info_properties_path, 'r') as target_file:
        temp_list = target_file.read().splitlines()
    for entry in temp_list:
        entry = entry.strip()
        # A Java properties file, so #/! comments and blank lines are legal and have to be
        # skipped: five of the macrobenchmarks/rust ones were generated with a timestamp comment
        # on the first line, which the macrobenchmarks/c ones happen not to have.
        if not entry or entry.startswith(('#', '!')):
            continue
        key, separator, value = entry.partition('=')
        if not separator:
            raise Exception(f'Error: not key=value in {info_properties_path}: {entry}')
        info_dict[key.strip()] = value.strip()

    # validate source file & script file path
    if "source_file" not in info_dict:
        raise Exception('Error: No source_file found in info.properties')
    if "script_file" not in info_dict:
        raise Exception('Error: No script_file found in info.properties')

    source_file_path = os.path.join(benchmark_root_dir, benchmark_name, info_dict["source_file"])
    script_file_path = os.path.join(benchmark_root_dir, benchmark_name, info_dict["script_file"])

    if not os.path.exists(source_file_path):
        raise Exception('Error: source_file not found: {}'.format(source_file_path))
    if not os.path.exists(script_file_path):
        raise Exception('Error: script_file not found: {}'.format(script_file_path))

    return source_file_path, script_file_path


def count_token(source_file_path: str) -> int:
    try:
        token_counter_sh = binary("run_token_counter.sh")
        count = subprocess.check_output(
            [token_counter_sh, source_file_path])
        return int(count.decode().strip().splitlines()[-1])
    except Exception as err:
        print("Error counting token for " + source_file_path)
        raise err


def check_java_version():
    """Validate java version must be 9+, so Xlog is supported"""
    java_version = subprocess.check_output(['java', '-version'], stderr=subprocess.STDOUT)
    pattern = '\"(\\d.+)\"'
    version_number = re.search(pattern, java_version.decode("utf-8"))[0]
    major_version = version_number[1:].split('.')[0]

    if int(major_version) < 9:
        raise Exception(f"java version: {major_version} detected. -Xlog not supported below java 9")


def environment_updater(memory_flag: bool, filename_log: str) -> Dict[str, str]:
    """Update JVM memory settings if memory_profiler enabled"""
    environment = os.environ.copy()
    if memory_flag:
        # validate java version
        check_java_version()
        # add Xlog environment variable for memory profiling
        xlog_flag = f'-Xlog:gc+heap=debug:file={os.path.join(__location__, filename_log)}'
        jvm_flags = os.environ.get('JVM_FLAGS')
        if jvm_flags:
            environment['JVM_FLAGS'] = f"{jvm_flags} {xlog_flag}"
        else:
            environment['JVM_FLAGS'] = f"{xlog_flag}"
        return environment
    else:
        return environment


# Each run's directory, named after its report, holds the reduced program, which can
# itself be a .json file; readers of a results tree find the reports by this name.
REPORT_NAME = re.compile(r"tmp_.+_itr\d+\.json")

# The reducer's stdout and stderr, kept in the run's directory.
REDUCER_LOG_NAME = "reducer.log"


def is_report_name(filename: str) -> bool:
    return REPORT_NAME.fullmatch(filename) is not None


def filename_generator(benchmark: str, reducer: str, iteration: int, timemark: str) -> Tuple[str, str]:
    """Generate proper names for report (and memory log if applicable)"""
    benchmark = os.path.basename(benchmark)
    filename_report = f"tmp_{benchmark}_{reducer}_{timemark}_itr{iteration}.json"
    filename_log = f"tmp_{benchmark}_{reducer}_{timemark}_itr{iteration}.log"

    return filename_report, filename_log


def get_extra_flags(reducer: str) -> str:
    """Extract extra flags (enviromental variables).
        currently only Perses is supported"""
    if reducer == 'perses':
        flag = os.environ.get('PERSES_FLAGS')
        return flag if flag else "Default"


def stat_value(value):
    # A run that left no complete stat file still gets a report, with "failed" in place
    # of its numbers, so one failed reduction neither aborts the sweep nor goes missing
    # from it; run_experiment.py counts such a row as failed.
    try:
        return int(value)
    except (TypeError, ValueError):
        return "failed"


def reducer_jar_sha256(reducer: str) -> Optional[str]:
    """Identifies the build that was measured.

    A checksum because nothing else is reliable: the version a jar prints can be stale, and
    the jar need not come from the commit the perses/ clone is at.
    """
    if reducer not in REDUCER_JARS:
        return None
    lookup = subprocess.run(
        ["bash", "-c", 'source "$1" && find_jar "$2"', "_",
         binary("jar_lookup.sh"), REDUCER_JARS[reducer]],
        check=False, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    if lookup.returncode != 0:
        return None
    digest = hashlib.sha256()
    with open(lookup.stdout.strip(), "rb") as jar:
        for chunk in iter(lambda: jar.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def report_generator(benchmark, reducer, reducer_flags, token_count, iteration, run_result: list,
                     experiment: Optional[str] = None, jar_sha256: Optional[str] = None):
    """Report initialization"""
    report = dict()
    report["Experiment"] = experiment
    report['Benchmark'] = benchmark
    report['Reducer'] = reducer
    report["Environment"] = reducer_flags
    report["Jar_sha256"] = jar_sha256
    report["Origin token count"] = token_count
    report["Iteration"] = iteration
    report["Query"] = stat_value(run_result[3])
    report["Time"] = stat_value(run_result[4])
    report["Token_remaining"] = stat_value(run_result[5])
    report["Ret_code"] = stat_value(run_result[6])
    return report


def run_reducer(command: List[str], log_path: str, echo: bool, environment: Dict[str, str]):
    """Runs a reducer wrapper, keeping its output in log_path and also printing it if echo is set."""
    with open(log_path, "wb") as log:
        if not echo:
            subprocess.run(command, check=False, stdout=log, stderr=subprocess.STDOUT, env=environment)
            return
        with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              env=environment) as process:
            for line in process.stdout:
                log.write(line)
                sys.stdout.buffer.write(line)
                sys.stdout.flush()


def output_manager(output_dir: str, filename_report: str, report: dict):
    """Manage sub-directory creation and output file"""
    output_filepath = os.path.join(output_dir, filename_report)
    # store benchmark to json file
    json_object = json.dumps(report, indent=4)
    print(json_object)
    with open(output_filepath, 'w') as out_file:
        out_file.write(json_object)
    print(f'Output path: {output_filepath}')


def main():
    # parameter handler
    args = parse_arguments()
    experiment = args.exp_name
    parameter = Parameter(
        args.benchmarks,
        args.reducers,
        args.show_subprocess,
        args.iterations,
        args.start_iter,
        args.list_reducers,
        args.memory_profiler,
        args.output_dir
    )
    print(parameter)

    # install token counter and reducers
    load_token_counter(parameter.show_subprocess)
    load_reducers(parameter.reducers, parameter.show_subprocess)

    failed_runs = 0
    # benchmark starts here
    for benchmark_name in parameter.benchmark_target:
        if benchmark_name[-1] == "/":
            benchmark_name = benchmark_name[:-1]

        # extract benchmark information (source file & test script)
        source_file_path, script_file_path = extract_info_properties(benchmark_name, __location__)

        # count benchmark tokens
        token_count = count_token(source_file_path)
        print(f"Benchmark {benchmark_name} has {token_count} original tokens")

        # reduction
        for reducer in parameter.reducers:
            print(f"{reducer} in process")
            # unique time mark distinguishes different configurations
            time = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
            reducer_flags = get_extra_flags(reducer)

            # iteration
            for iteration in range(parameter.start_iter, parameter.iterations):
                print(f"***** Iteration: {iteration} *****")

                # create report filename (and log filename if applicable)
                filename_report, filename_log = filename_generator(benchmark_name, reducer, iteration, time)

                # setup environment variables for subprocess
                environment = environment_updater(parameter.memory_profiler, filename_log)

                # The reducer scripts copy the reduced program and the patched oracle into the
                # directory they are given under fixed names, so a shared directory keeps only
                # the last run's; each run gets its own, named after its report.
                run_output_dir = os.path.join(parameter.output_dir, os.path.splitext(filename_report)[0])
                os.makedirs(run_output_dir)

                # tmp file for reducer's output
                fd, fname = tempfile.mkstemp()
                os.close(fd)

                # Per run, not per sweep: a jar can be replaced while a long sweep is running.
                jar_sha256 = reducer_jar_sha256(reducer)
                run_reducer(
                    [reducer_script(reducer),
                     script_file_path,
                     source_file_path,
                     run_output_dir,
                     fname],
                    os.path.join(run_output_dir, REDUCER_LOG_NAME),
                    parameter.show_subprocess,
                    environment)

                # retrieve reduction results
                with open(fname, "r") as output:
                    run_result = output.read().strip().split("\n")
                    if len(run_result) != 7:
                        run_result = ["unknown", "unknown", "unknown", "failed", "failed", "failed", run_result]
                os.remove(fname)

                report = report_generator(benchmark_name, reducer, reducer_flags, token_count, iteration, run_result,
                                          experiment, jar_sha256)
                output_manager(parameter.output_dir, filename_report, report)
                if report["Ret_code"] != 0:
                    failed_runs += 1

    # Callers that run one benchmark at a time only look at the exit status.
    if failed_runs:
        sys.exit(f"{failed_runs} runs failed; see {REDUCER_LOG_NAME} in their directories "
                 f"under {parameter.output_dir}")


if __name__ == "__main__":
    main()
