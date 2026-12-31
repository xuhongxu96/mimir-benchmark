package p
type S[T comparable] struct {
 m map[T]T
}
func (s S[T]) M1(node T) {
 defer delete(s.m, node)
}
var _ = S[int]{}
