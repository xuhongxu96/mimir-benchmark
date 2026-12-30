typedef signed      int8_t;
typedef short     int16_t;
typedef int int32_t;
typedef unsigned      uint8_t;
typedef unsigned short     uint16_t;
typedef unsigned     uint32_t
                                       ;
       int8_t
(safe_add_func_int8_t_s_s)(int8_t si1, int8_t si2 )
{
  return
    (si1      );
}
       int16_t
 safe_mod_func_int16_t_s_s (int16_t si1, int16_t si2 )
{
  return
    (si1 % si2);
}
       uint16_t
 safe_mul_func_uint16_t_u_u (uint16_t ui1, uint16_t ui2 )
{
  return (              ui1)                      ;
}
       uint16_t
 safe_lshift_func_uint16_t_u_u (uint16_t left, unsigned     right )
{
  return
    (left << (              right));
}
       uint16_t g_35          ;
       int32_t g_139     ;
       uint16_t g_141          ;
       uint32_t g_203              ;
       int8_t g_317     ;
       uint16_t g_326[8]                                                                           ;
       int32_t g_327[4][1]                           ;
       int8_t g_332     ;
       int32_t g_370[6]                           ;
                int32_t g_539[9]                                                                                    ;
       int8_t g_1271        ;
       uint32_t g_2447              ;
                int8_t g_2888     ;
static int32_t func_42(            );
       static uint16_t func_77(int16_t     );
       static uint8_t func_94(                            );
              int8_t func_25(uint8_t p_26, uint16_t p_27              )
{
    int8_t l_47     ;
    int32_t l_3147[4];
    int8_t l_3167        ;
    int i      ;
    for (i = 0; i < 4; i++)
        l_3147[i] = 0xE67C8840L;
    if ((       func_42(                   )))
    {
        int8_t l_3157        ;
        uint8_t l_3166 = 1UL;
                   (0x1DA2L == (                          ((            ((((                                (((g_2447 | ((        l_3157) >= ((                           ((l_3157 >= (          (                         ((( 3L) != ((l_3147[1]         ) && (             (p_26 ^ (p_27 = (((                         ((((((0UL         )            )        )                 )         )    )) <= 6L)              ))))))      ))))   ))           )))          )))       )          )               ))        )));
        {
            uint16_t l_3176          ;
            for (        ;            ;          )
            {
                if (((((               g_370[p_26])                  ) != ((g_317          ) && (safe_lshift_func_uint16_t_u_u((safe_mod_func_int16_t_s_s(((l_3166 == (safe_mul_func_uint16_t_u_u((((safe_add_func_int8_t_s_s(l_3176, (                         (0x7979L                                                                                        ))))             )        ), p_27))) ^ p_27), 0xE468L)), p_27))))               ))
                {
                    g_539[4] ^= l_47;
                }
                {
                    for (l_3166 = 0; (l_3166     );            )
                    {
                    }
                }
            }
        }
    }
    return l_3167;
}
       int32_t func_42(        p_43)
{
    int32_t l_79[9][7][4]                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 ;
    if ((                        (((       ((                             (((                        (g_35, (((                            ((5UL <=        ((                         (p_43, (                         ((             p_43), ((                         ((       ((                          ((                          ((                        ((func_77(l_79[4][3][3])                                                                                                                                                                                                                                       ), l_79[4][3][3]))               ))     ))        )         )               ))      )))))      ))      ))          )      )))                 )       ))      )          )         )               )))
    {
    }
    return g_326[2];
}
              uint16_t func_77(int16_t p_78)
{
    int32_t l_83              ;
    if (( p_78))
    {
        {
if ((((                           (       ((((0xBE7BL & (                         (p_78, (((                         (l_83              ))       ) < (                         ((g_1271 &= func_94(         ))                                                               ))))))     )        )      )   ))       )         ))
            {
            }
        }
    }
    return g_327[1][0];
}
              uint8_t func_94(uint32_t p_95, uint32_t p_96)
{
    {
        {
            {
                if (((                            (((                         ((p_95      )                                                                                                                                                                                                                      ))         )       ))         ))
                {
                    g_139 |= p_95;
                    if ((        g_370[1]))
                    {
{
                        return g_203;
                    }
                    }
                }
                {
                    int32_t l_1192              ;
                    {
                                        ((5L > (                          (((          ((l_1192 == ((                          (((((                         ((                         (g_141, ((p_96 && (1L ^ ( (g_139 = ((((g_332                   )      )       )           )))))        )))        ))               )        )            )        ))        ))        ))          )        )))         );
                    }
                }
            }
        }
    }
    return p_96;
}
int main (                      )
{
                      if (( g_2888    ) )
{
g_539[4] ^= g_1271;
}
}
