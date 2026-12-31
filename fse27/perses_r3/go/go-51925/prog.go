package main
import "fmt"
type IntLike interface {
}
func Reduce[T    , U any, Uslice  []U](function func(T, U) T, sequence Uslice, initial T) T {
 result := initial
 for _, x := range sequence {
           function(result, x)
 }
 return result
}
func min[T IntLike](x, y T) T {
 return y
}
func Min[T IntLike, NumSlice  []T](nums NumSlice) T {
 return Reduce(min[T], nums, nums[0])
}
func VarMin[T IntLike](nums ...T) T {
 return Min(nums)
}
type myInt int
func main() {
 seq := []myInt{    }
 fmt.Println(VarMin(seq...))
}
