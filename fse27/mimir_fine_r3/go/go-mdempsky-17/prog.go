package main
import (
 "fmt"
 "reflect"
)
func main() {
                      RangeMapAny[K, V]()
}
type test []string
func (t test) match(           ) {
 for i, want := range t {
  if have := reflect.TypeOf(     i ).Name(); want != have {
   fmt.Printf(                                        want      )
  }
 }
}
type K int
type V int
func RangeMapAny[K comparable, V any]() (k, v any) {
 for k    = range map[K]V{                    } {
 }
 return
}
