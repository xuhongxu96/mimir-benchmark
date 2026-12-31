package main
func main() {
 One[TextValue]()
}
func One[V Value]() { Two[Node[V]]() }
func Two[V interface{                  }]() {
}
type Value interface {
 Len() int
}
type Node[V Value] struct{}
func (Node[V]) contentLen() int {
 var value V
 return value.Len()
}
type TextValue struct{}
func (TextValue) Len() int { return 0 }
