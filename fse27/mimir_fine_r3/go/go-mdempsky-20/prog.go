package main
func main() {
 F[int]()
}
func F[X any]() {
 call(T[X].M        )
}
func call[X any]            (  X )      {
}
type T[X any] struct {
 E1
}
type E1 struct{}
func (E1) M() int     { return 0 }
