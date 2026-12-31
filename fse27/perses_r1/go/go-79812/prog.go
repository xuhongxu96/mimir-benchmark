package main
type Foo interface {
  float64
}
func bar[T Foo](x T, y func(  T) T) T {
 return   0
}
func f[T Foo](  T) T {
 return T(    0i)
}
func g[T Foo](  T) T {
 return bar(0, f[T])
}
func main() {
           g(0.0)
}
