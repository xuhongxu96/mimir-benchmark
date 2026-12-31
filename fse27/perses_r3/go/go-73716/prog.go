package main;
import "fmt";
type EP func();
type F func(EP) EP;
func main() {
 eps := []EP{ep1     };
 var h EP;
 for _, ep := range eps {
  h = F(func(  EP) EP {
   return func() {
    ep();
   };
  })(h);
 };
};
func ep1() {
};
func ep2() {
 fmt.Printf("ep2\n");
};
