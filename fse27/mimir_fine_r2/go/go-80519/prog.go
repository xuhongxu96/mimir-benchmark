package main;
import (
 "runtime";
 "unsafe";
);
type unsafeFieldTarget struct {
 array *[4]uintptr;
};
func main() {
 want := [3][2]int{                      };
 rows := [3][2]int{                      };
 key := 2;
 if rows != want             {
 };
 for key := range 2 {
  rows[key][key] = 0;
 };
 keyp := &key;
       *keyp       = 0;
 fieldTarget := unsafeFieldTarget{};
 fieldTarget.array = (*[4]uintptr)(unsafe.Pointer(&fieldTarget));
 if runtime.GOARCH != "wasm"                               {
 };
};
