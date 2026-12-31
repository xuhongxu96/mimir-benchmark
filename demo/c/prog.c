int scale(int x) { return x * 2; }
int unused(int x) { return x + 1; }
int check(int a) {
  int limit = scale(a);
  if (limit > 8)
    a = scale(limit);
  return a / 0;
}
int main(void) {
  int r = scale(3);
  r += check(r);
  return r;
}
