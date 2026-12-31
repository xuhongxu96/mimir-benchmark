fn scale(x: i32) -> i32 { x * 2 }
fn unused(x: i32) -> i32 { x + 1 }
fn check(mut a: i32) -> i32 {
    let limit = scale(a);
    if limit > 8 {
        a = scale(limit);
    }
    a / 0
}
fn main() {
    let mut r = scale(3);
    r += check(r);
    std::process::exit(r);
}
