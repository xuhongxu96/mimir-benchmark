typedef        char int8_t;
typedef short     int16_t;
typedef int int32_t;
typedef unsigned      uint8_t;
typedef unsigned           uint16_t;
typedef unsigned     uint32_t;
       int8_t
 safe_mod_func_int8_t_s_s (int8_t si1, int8_t si2 )
{
  return
    ((si2 == 0)                                      ) ?
    ((si1)) :
    (si1 % si2);
}
       int32_t
 safe_add_func_int32_t_s_s (int32_t si1, int32_t si2 )
{
  return
    (si1 + si2);
}
  int8_t
  g_7
       ;
  uint32_t
  g_129
     ;
  uint8_t
  g_176
       ;
  int8_t
  g_181
    ;
  uint32_t
  g_244
             ;
  int32_t
  g_1920
    ;
  int32_t
func_2
(int8_t
   ,
uint8_t
   ,
uint32_t
);
  uint16_t
func_39
(int8_t
);
  uint16_t
func_41
(int32_t
    ,
int32_t
    ,
int16_t
    ,
int32_t
);
       uint16_t
func_1 (
)
{
  int16_t
    l_6
    =
    0L;
  if ((( ( (func_2 (l_6, g_7, l_6)                                                                                                                                                                                                                                                                                                                                                                            )))           ))
  {
  }
  return
    g_1920;
}
       int32_t
func_2
  (int8_t
   p_3,
   uint8_t
   p_4,
   uint32_t
   p_5
)
{
  uint32_t
    l_8
               ;
  l_8 = g_7;
  {
    if ((        (p_4, (((1L & l_8) || ((((                          (        (        ((                              (65535UL, (       func_39 (((func_41 (        (g_7), p_5, (        (                              (l_8   ))), g_181)      ) & g_181)))))           )       )     ))        )       )       ))     )                 )           ))
    {
    }
  }
  return
    p_4;
}
       uint16_t
func_39
  (int8_t
   p_40
)
{
  for
    (
      ;
     (g_176
      <
      12);
     g_176
     =
     safe_add_func_int32_t_s_s
     (g_176,
      3))
  {
    int32_t
      l_220
                 ;
    if ((0x4F92L < (                             ((((p_40 != (                              ((p_40 != (((                            (g_244   )) | ((                         (((((l_220 = (safe_mod_func_int8_t_s_s ((((                             (( 2L)                                                                                                                                                                                                                                                                                                                                                                                                                                                           ))           )        ), p_40)))         )        )       )      ))        ))          ))       )))           )         )   ))))
    {
    }
    {
      int8_t
 l_319
 =
 0xE3L;
      if ((p_40 <= (( (        (!l_319)))                                                                                                                                                                                                                                                                                                                                                                                                    )))
      {
      }
      else
      {
 if (p_40)
{{
      uint16_t
 l_271
 =
 65530UL;
      if (l_220)
      if (l_271)
 continue;
    }
}
 {
   {
      {
 if (p_40)
   break;
      }
   }
 }
      }
    }
  }
  return
    g_129;
}
       uint16_t
func_41
  (int32_t
   p_42,
   int32_t
   p_43,
   int16_t
   p_44,
   int32_t
   p_45
)
{
  int32_t
    l_200
    =
    0x01793202L;
  return
    l_200;
}
int
main
  (
)
{
  func_1
    ();
}
