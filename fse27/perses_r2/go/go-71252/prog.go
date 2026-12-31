package main
import "fmt"
func peek[V any](v V) (V, bool) { return v, true }
func main() {
 blk3, _ := peek(new([1024]byte))
 if got := len(          blk3[:]      ); got != 1024 {
        fmt.Sprintf("len(Rec{...}.Data) = %d, want 1024"     )
 }
}
