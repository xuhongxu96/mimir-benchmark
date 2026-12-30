typedef signed      int8_t;
typedef short     int16_t;
typedef int int32_t;
typedef unsigned      uint8_t;
typedef unsigned           uint16_t;
typedef unsigned     uint32_t;
int printf (const char *, ...);
       void
platform_main_end(uint32_t crc, int flag) {
  printf("checksum = %X\n", crc);
}
       int32_t(safe_mod_func_int32_t_s_s)(int32_t si1, int32_t si2) {
  return
                                                            (si1      );
}
       uint8_t(safe_mod_func_uint8_t_u_u)(uint8_t ui1, uint8_t ui2) {
  return
                 (ui1      );
}
       uint16_t(safe_mul_func_uint16_t_u_u)(uint16_t ui1, uint16_t ui2) {
  return (              ui1)                      ;
}
       uint32_t(safe_add_func_uint32_t_u_u)(uint32_t ui1, uint32_t ui2) {
  return ui1      ;
}
       uint32_t crc32_tab[256];
       uint32_t crc32_context               ;
       void crc32_gentab(    ) {
  uint32_t crc;
  int i   ;
  for (i = 0; i < 256; i++) {
    crc = i;
    crc32_tab[i] = crc;
  }
}
       void crc32_byte(        b) {
  crc32_context = ((crc32_context     )             ) ^
                  crc32_tab[(crc32_context ^ b)       ];
}
       void crc32_8bytes(         val) {
  crc32_byte((val     )       );
}
       void transparent_crc(uint32_t val, char* vname, int flag) {
  crc32_8bytes(val);
}
struct S0 {
  int32_t f0;
        uint16_t f1;
};
struct S1 {
};
struct S2 {
  int32_t f0;
  uint8_t f1;
  uint32_t f3;
  int16_t f4;
  int16_t f5;
};
             struct S0 g_5[1]
                                                                  ;
       uint32_t g_16              ;
       uint16_t g_22          ;
       struct S2 g_28                                                        ;
       struct S2 g_76[5][4][10]
                                                                   ;
       int32_t g_162     ;
       struct S2 g_290                                               ;
       uint16_t g_380[4][3]
                                                           ;
       struct S1 g_415
                                                              ;
       int32_t g_447     ;
       uint16_t g_449      ;
       uint16_t g_472[2][2][10]
                         ;
       int16_t g_584        ;
       int16_t g_766          ;
       int32_t func_6(int32_t    , uint32_t    , uint32_t    );
       int32_t func_20(      int8_t     );
       uint32_t func_30(                            );
       int8_t func_48(
                                                 );
       uint32_t func_1(    ) {
  uint32_t l_10 = 0x80EBBD48L;
  struct S2 l_1174[ ] = {{0x1747EB85L                                        },
                         {0L                                           },
                         {0x1747EB85L                                        },
                         {0L                                           },
                         {0x1747EB85L                                        },
                         {0L                                           }
                                                                        };
                  (g_5   , func_6(l_10, g_5[0].f0, l_10));
  return l_1174[5].f3;
}
       int32_t func_6(int32_t p_7, uint32_t p_8, uint32_t p_9) {
  int16_t l_854     ;
  struct S2 l_872 = {0xB5C80C62L, 0xAEL,  3L, 1UL, 0x456CL              };
  for (        ;               ;      ) {
    uint32_t l_13[ ][6][7] = {
        {{0x881DDA8DL
                                   },
         {4294967295UL
                     },
         {0x6B51F0EFL
                                  },
         {0x6B51F0EFL
                                   },
         {0xFC0336AEL
             },
         {0x0335900BL, 0x6B51F0EFL, 0x407374FDL, 0x6B51F0EFL, 0x0335900BL,
          0x407374FDL, 4294967295UL}},
        {{4294967295UL
                      }
                                   },
        {{0x6B51F0EFL
                                   }
                                   },
        {{0x0335900BL
                     }
                                    },
        {{4294967295UL
                      }
                            },
        {{4294967290UL
                                   }
                                     }};
                                        {
      g_16 = (                            ((0x4FL > p_8)   ));
      for (p_9 = 1; (p_9 <= 5); p_9 += 1) {
        l_854 = (l_13[p_9][p_9][(p_9    )] != func_20(l_13[0][5][6]));
      }
      if (((safe_mul_func_uint16_t_u_u(
               (                        (
                   p_7
                            )),
               4UL))
                  )) {
        if (l_872.f5) {
          return p_9;
        }
      } else {
                                            {
          for (       ; (p_9     );         ) {
            l_854 = (l_13[p_9][p_9][(p_9    )]                          );
          }
          if (((safe_mul_func_uint16_t_u_u
                       )
                      )) {
                (( ((                        (
                        p_9,
                        ((                         (
                             ((
                               (((                         (
                                     (
                                          (((                         (
                                                (                            (
                                                    (                         (
                                                        (                        (
                                                            g_766
                                                                        )
                                                             ))
                                                     ))
                                                   )) ==
                                            (                          (
                                                ((                          (
                                                     65529UL,
                                                     ( (                            (
                                                           ((l_854
                                                                             )
                                                               )
                                                            ))           )
                                                              )))     )
                                                        )))        ))
                                          ))               )           ))
                                     )
                                  ))
                           )))
                       ))             );
          }      {
                                                                    {
              for (             ; (l_872.f5      );
                   l_872.f5 =                          (l_872   , 1)) {
              }
            }
          }
        }
      }
    }
  }
}
       int32_t func_20(             p_21) {
  uint8_t l_772 = 0x7AL;
  for (        ; (g_16 < 56); ++g_16) {
    if (p_21) {
      uint32_t l_780 = 6UL;
      if (((p_21 >
            ((safe_mod_func_int32_t_s_s(
                 (g_447 ^=
                  (        (                             (
                       (                         (
                           ((((                  l_780)
                                       )
                                    )          )
                               ))
                        )))),
                 4294967293UL))       )) > p_21)) {
      } else {
                                {
          {
                (((( 2L)       ) !=
                  (func_30(          )
                         ))
                         );
          }
        }
      }
    }
  }
  return l_772;
}
       uint32_t func_30(                            ) {
  struct S0 l_74
                                                      ;
        struct S2 l_586                                                  ;
      ((                          (
           (                            (
               (                             (
                   (                         (
                       (0L ^
                        (                            (
                            0UL,
                            (                         (
                                (                          (
                                    (func_48(
                                                (
                                             g_28.f3
                                                                      ),
                                         l_74.f1, l_586
                                                 )        )
                                             ))
                                       )))))
                                ))
                    ))
                        ))
                  ))       );
  return g_162;
}
       int8_t func_48(uint8_t p_49, uint8_t p_50,       struct S2 p_51
                                                 ) {
  uint8_t l_602      ;
         {
    if (g_290.f4) {
      {
        g_76[2][0][9] = g_76[3][3][5];
      }
    }
  }
    ((                           (p_49, (((                                 (((                    (           (                          (((((                              ((                             ((p_51.f5 && (((        ((                           (((                          ((                           (1UL, ((g_415      , (((((((                         (g_415         , ((g_449 = ( ((((g_16        )          ) < (       ((safe_add_func_uint32_t_u_u (((safe_mod_func_uint8_t_u_u ((0xFB361449L <= g_584), l_602)) && g_380[1][1]), 0x3DA468F6L)) || g_472[1][1][4])))            )))         )))        )        )     )                )          )          ))         )))          ))         )             ))         ))       )            ))   ))    ))               )          )        )                ))))         )))       )               )))      );
  return g_22;
}
int main(                      ) {
  int print_hash_value = 0;
  crc32_gentab();
  func_1();
  transparent_crc(g_16, "g_16", print_hash_value);
  platform_main_end(crc32_context               , print_hash_value);
}
