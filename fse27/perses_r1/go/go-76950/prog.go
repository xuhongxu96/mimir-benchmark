package p;
func MatchLog(input string) bool {
 pos := 0;
 n := len(input);
 matchState := -1;
 var c byte;
 goto State12;
State8:
 goto State65;
State12:
 if pos >= n {
  goto End;
 };
 c = input[pos];
 switch {
 case c == '[':
  goto State8;
 };
State64:
 matchState = 179;
  goto End;
 goto State64;
State65:
State66:
 matchState = 181;
  goto End;
 goto State66;
End:
 if matchState != -1 {
  switch matchState {
  case 178:
  case 156:
  case 157                                                                                          :
  case 176     , 181          :
  case 179, 184:
  case 180:
  };
 };
 return false;
};
