package main;
import (
 "runtime";
 "unsafe";
);
var unsafeAliased    unsafe.Pointer;
func main() {
 want := [3][2]int{                      };
 rows := [3][2]int{                      };
 key := 2;
 if rows != want || key != 1 {
 };
 for key := range 2 {
  rows[key][key] = 0;
 };
 panicked := false;
 if runtime.GOARCH != "wasm"                               {
  if  panicked {
  };
 };
};
