package main
import "fmt"
type Cache[V any] struct{ v V }
func (c  Cache[V]) Peek() (V, bool) { return c.v, true }
func main() {
 c :=  Cache[*[2048]byte]{                  }
 blk2, _ := c.Peek()
 if got := len(blk2[:]); got != 2048 {
        fmt.Sprintf("len(blk2[:]) = %d, want 2048"     )
 }
}
