package main;
func main() {
 m := map[float64]int{};
 start := true;
 for    v := range m {
  if start {
   clear(m);
  } else {
   panic(v);
  };
 };
};
