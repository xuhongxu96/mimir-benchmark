package main
import (
 "fmt"
 "reflect"
)
func main() {
                        RangeArrayAny[V]()
}
type test []string
func (t test) match(           ) {
 for i, want := range t {
  if have := reflect.TypeOf(     i ).Name(); want != have {
   fmt.Printf(                                        want      )
  }
 }
}
type V int
func RangeArrayAny[V any]() (k, v any) {
 for k, v = range [   ]V{         } {
 }
 return
}
