package main
type FieldDef[T any] struct {
         Rule[T]
}
type Rule[T any] = func(FieldDef[T])
type StringRule = Rule[string]
func main() {
}
