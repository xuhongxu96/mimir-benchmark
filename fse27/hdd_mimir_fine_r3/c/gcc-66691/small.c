typedef signed      int8_t;
typedef short     int16_t;
typedef int int32_t;
typedef          char uint8_t;
typedef unsigned           uint16_t;
typedef unsigned     uint32_t;
typedef          long          uint64_t;
       int8_t safe_mod_func_int8_t_s_s (int8_t si1, int8_t si2) {
  return ((si2 == 0)
                                                           ) ? ((si1))
                                                              : (si1 % si2);
}
       int32_t safe_add_func_int32_t_s_s (int32_t si1, int32_t si2) {
  return (((si1    ) && (si2    )
                                                             )
                                                              )
             ? ((si1))
             : (si1 + si2);
}
       uint8_t safe_add_func_uint8_t_u_u (        ui1             ) {
  return ui1      ;
}
       uint8_t safe_mod_func_uint8_t_u_u (uint8_t ui1, uint8_t ui2) {
  return (ui2 == 0) ? ((ui1)) : (ui1 % ui2);
}
       uint8_t safe_rshift_func_uint8_t_u_u (uint8_t left, unsigned     right) {
  return
                                         (left                         );
}
       uint16_t safe_mul_func_uint16_t_u_u (         ui1              ) {
  return (              ui1)                      ;
}
       uint16_t safe_rshift_func_uint16_t_u_s (uint16_t left, int right) {
  return
                                                        (left                );
}
       uint32_t safe_add_func_uint32_t_u_u (uint32_t ui1, uint32_t ui2) {
  return ui1 + ui2;
}
       uint32_t crc32_tab[256];
       uint32_t crc32_context               ;
       void crc32_byte(        b) {
  crc32_context = ((crc32_context     )             ) ^
                  crc32_tab[(crc32_context ^ b)       ];
}
       void crc32_8bytes(         val) {
  crc32_byte((val     )       );
}
       void transparent_crc(uint64_t val, char *vname, int flag) {
  crc32_8bytes(val);
}
       int32_t g_2              ;
       uint8_t g_5        ;
       int8_t g_8        ;
       int32_t g_53        ;
       int32_t g_55        ;
       int32_t g_64              ;
       int16_t g_65          ;
       int32_t g_66              ;
       uint32_t g_67               ;
       uint32_t g_130               ;
       int32_t g_137[9][10]
                                                                  ;
static uint8_t func_14(int16_t     , uint32_t     , int8_t     );
       uint8_t func_20(uint32_t     , uint8_t     );
       uint32_t func_37(int32_t     );
       uint16_t func_73(int8_t     , uint16_t     , uint16_t     );
       uint32_t func_80(int32_t     , uint32_t     , uint8_t     ,
                        uint16_t     );
static uint16_t func_1(    ) {
  uint32_t l_9 = 1UL;
  int32_t l_1104[ ] = {0L, 0xA578909DL, 0L, 0xA578909DL};
  if ((((safe_rshift_func_uint8_t_u_u(
            func_14(
                (                          (
                    (func_20(l_9,        (l_9     ))
                          )
                       )),
                g_66, l_9),
            1))
           )         )) {
    int16_t l_1057[3];
    int i   ;
    for (i = 0; i < 3; i++)
      l_1057[i] = 0L;
    if ((safe_mod_func_int8_t_s_s(
            (0xD43DL
                                  ),
            l_1057[1]))) {
      uint32_t l_1074[1];
      for (i = 0; i < 1; i++)
        l_1074[i] = 2UL;
      for (g_65 = 0; (g_65 <= 2); g_65 += 1) {
        g_2 = (safe_add_func_uint32_t_u_u(
            (((4L & (safe_mod_func_uint8_t_u_u(l_1057[g_65], g_5))) > 0L) <=
             (l_1057[g_65]        )),
            ((                         (
                 (safe_mul_func_uint16_t_u_u
                               ),
                 l_1074[0]))              )));
        if ((g_64 ==
             (safe_add_func_int32_t_s_s(
                 (((safe_add_func_uint8_t_u_u
                                 )
                               ) ||
                  0xA92BL),
                 g_5)))) {
          for (g_2 = 0; (g_2 != 22); ++g_2)
          g_137[4][4] =
              (((g_8
                                            )
                     )         );
        }
      }
    }
  }
  return l_1104[3];
}
       uint8_t func_14(int16_t p_15, uint32_t p_16, int8_t p_17) {
  int32_t l_820 = 3L;
  for (g_55 = 7; (g_55     ); g_55 -= 1) {
    for (p_17 = 0; (p_17 <= 8); p_17 += 1) {
      if (g_137[p_17][p_17]) {
        g_53 =
            ((safe_rshift_func_uint16_t_u_s(
                 (((p_15
                                                                 )        )
                     ),
                 g_130))         );
      } else {
        for (g_67 = 0; (g_67 <= 8); g_67 += 1) {
        }
      }
    }
    g_137[0][9] =
        ((                           (
             (safe_rshift_func_uint8_t_u_u
                   ),
             g_67))     );
  }
  if ((g_2
                     ))
         {
    g_137[3][8] =
        (0UL
                                                            );
  }
  return l_820;
}
       uint8_t func_20(uint32_t p_21, uint8_t p_22) {
         {
        (((       (func_37(((                             (
                                0x37D4L
                                                              ))       ))
                       )       )
               )        );
  }
  return g_53;
}
       uint32_t func_37(        p_38) {
  uint32_t l_92 = 1UL;
  uint32_t l_580 = 7UL;
         (                          (
      (( func_73(
           ( (                             (
                      (g_55      ,
                       ((((4294967295UL ^
                           func_80(((                           (
                                        (0xE53FL          )
                                                     ))        ),
                                   g_53, g_130, p_38))
                              )        )        )
                           )
                ))),
           l_92, l_580))
          )
             ));
  return g_137[0][9];
}
       uint16_t func_73(int8_t p_74, uint16_t p_75, uint16_t p_76) {
  for (g_5 = 0;            ;                                        ) {
                                           {
             {
        return p_75;
      }
    }
  }
}
       uint32_t func_80(int32_t p_81, uint32_t p_82, uint8_t p_83,
                        uint16_t p_84) {
  uint16_t l_563 = 65526UL;
  g_2 = l_563;
  return l_563;
}
int main(    ) {
  int print_hash_value = 0;
  func_1();
  transparent_crc(g_67, "g_67", print_hash_value);
}
