package main;
func rotate(s []int, m int) {
    buf := make([]int, m);
    copy(buf, s);
};
func main() {
    a0 := [...]int{         };
    rotate(a0[:], -3);
};
