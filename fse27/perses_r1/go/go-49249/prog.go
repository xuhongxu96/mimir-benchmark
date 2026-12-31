package p;
func f() int {
 var a, b struct {
  s struct {
   s struct {
    byte;
    float32;
   };
  };
 };
  return func() int {
   a = struct {
    s struct {
     s struct {
      byte;
      float32;
     };
    };
   }{b.s};
   return 0;
  }();
};
