    trait Trait1 {
  type C;
}
struct T1;
impl Trait1 for T1 {
  type C = usize;
}
    trait Callback<T: Trait1>: FnMut( T           ::C) {}
    struct State<T: Trait1> {
  callback: Option<Box<    Callback<T>>>
}
impl<T: Trait1> State<T> {
  fn new() -> Self { Self { callback: None } }
  fn test_cb(     self, d:  T           ::C) {
    (self.callback         .unwrap())(d)
  }
}
fn main() {
  let     s = State::<T1>::new();
  s.test_cb(1);
}
