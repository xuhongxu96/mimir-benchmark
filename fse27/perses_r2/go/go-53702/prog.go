package main;
type Elem struct{};
func ( Elem) Wait(         func()) {};
type Base struct {
 elem [8] Elem;
};
var g_val = 1;
func (s  Base) Do() *int {
 resp := &g_val;
 for _, e := range s.elem {
  e.Wait(func() {
   *resp = 0;
  });
 };
 return resp;
};
func main() {
};
