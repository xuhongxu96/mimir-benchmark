set -xe
ccomp --version

OUTDIR=result_260420
CASES=$(echo c_benchmarks/*)
# CASES=$(echo c_benchmarks/{gcc-64990,gcc-65383,gcc-66186})
echo $CASES

./run_exp_parallel_c.py -s c_benchmarks/* -r perses_dfs -o result_260401 -j 1
./run_exp_parallel_c.py -s c_benchmarks/* -r perses_wprobdd -o result_260401 -j 1

./run_exp_parallel_c.py -s $CASES -r finer_dag_as_list_wprobdd_no_reg_reduce -o $OUTDIR -j 1
./run_exp_parallel_c.py -s $CASES -r fine_dag_as_list_wprobdd_no_reg_reduce -o $OUTDIR -j 1
./run_exp_parallel_c.py -s $CASES -r dag_as_list_wprobdd_no_reg_reduce -o $OUTDIR -j 1

./run_exp_parallel_c.py -s $CASES -r finer_dag_as_list_dfs_no_reg_reduce -o $OUTDIR -j 1
./run_exp_parallel_c.py -s $CASES -r fine_dag_as_list_dfs_no_reg_reduce -o $OUTDIR -j 1
./run_exp_parallel_c.py -s $CASES -r dag_as_list_dfs_no_reg_reduce -o $OUTDIR -j 1

./run_exp_parallel_c.py -s $CASES -r finer_dag_as_list_wprobdd -o $OUTDIR -j 1
./run_exp_parallel_c.py -s $CASES -r fine_dag_as_list_wprobdd -o $OUTDIR -j 1
./run_exp_parallel_c.py -s $CASES -r dag_as_list_wprobdd -o $OUTDIR -j 1

./run_exp_parallel_c.py -s $CASES -r finer_dag_as_list_dfs -o $OUTDIR -j 1
./run_exp_parallel_c.py -s $CASES -r fine_dag_as_list_dfs -o $OUTDIR -j 1
./run_exp_parallel_c.py -s $CASES -r dag_as_list_dfs -o $OUTDIR -j 1

./run_exp_parallel_c.py -s $CASES -r perses_dfs_zeroed -o $OUTDIR -j 1
./run_exp_parallel_c.py -s $CASES -r perses_wprobdd_zeroed -o $OUTDIR -j 1
./run_exp_parallel_c.py -s $CASES -r perses_dfs_zeroed_no_reg_reduce -o $OUTDIR -j 1
./run_exp_parallel_c.py -s $CASES -r perses_wprobdd_zeroed_no_reg_reduce -o $OUTDIR -j 1

./run_exp_parallel_c.py -s $CASES -r hdd_mimir_fine_wprobdd -o $OUTDIR -j 1
./run_exp_parallel_c.py -s $CASES -r hdd_mimir_dag_wprobdd -o $OUTDIR -j 1
./run_exp_parallel_c.py -s $CASES -r hdd_mimir_fine_dfs -o $OUTDIR -j 1
./run_exp_parallel_c.py -s $CASES -r hdd_mimir_dag_dfs -o $OUTDIR -j 1
./run_exp_parallel_c.py -s $CASES -r hdd_wprobdd -o $OUTDIR -j 1
./run_exp_parallel_c.py -s $CASES -r hdd_dfs -o $OUTDIR -j 1
