long long a;
int b;
unsigned c;
long d;
short e;
int main() {
  unsigned f = 9;
  long long g = -1L;
  c = ~0;
  a = -(-g ^ (f | b)) * ~(~0 || 0);
  if (c > a)
    printf("l_1845=%llu\n", (long long)3);
  e = d;
}
