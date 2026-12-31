package main

func scale(x int) int  { return x * 2 }
func unused(x int) int { return x + 1 }
func check(a int) int {
	limit := scale(a)
	if limit > 8 {
		a = scale(limit)
	}
	return a / 0
}
func main() {
	r := scale(3)
	r += check(r)
	println(r)
}
