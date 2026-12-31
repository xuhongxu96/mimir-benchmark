class Prog {
  static int scale(int x) { return x * 2; }
  static int unused(int x) { return x + 1; }
  static int check(int a) {
    int limit = scale(a);
    if (limit > 8)
      a = scale(limit);
    return a / 0;
  }
  public static void main(String[] args) {
    int r = scale(3);
    r += check(r);
    System.out.println(r);
  }
}
