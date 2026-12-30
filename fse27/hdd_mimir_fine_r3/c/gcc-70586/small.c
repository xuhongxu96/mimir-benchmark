typedef signed      int8_t;
typedef short     int16_t;
typedef int int32_t;
typedef unsigned      uint8_t;
typedef unsigned           uint16_t;
typedef unsigned     uint32_t;
       int16_t
(safe_sub_func_int16_t_s_s)(                         )
{
}
       int16_t
 safe_mod_func_int16_t_s_s (                         )
{
}
       int32_t
 safe_mod_func_int32_t_s_s (int32_t si1, int32_t si2 )
{
  return
    ((si2 == 0) || ((si1                   ) && (si2        ))) ?
    ((si1)) :
    (si1 % si2);
}
       uint32_t
 safe_add_func_uint32_t_u_u (uint32_t ui1, uint32_t ui2 )
{
  return ui1 + ui2;
}
       uint32_t
 safe_sub_func_uint32_t_u_u (uint32_t ui1, uint32_t ui2 )
{
  return ui1 - ui2;
}
       int8_t g_4        ;
       uint8_t g_12      ;
       int16_t g_188          ;
       int32_t g_247     ;
       uint32_t g_540 = 0x03F238A4L;
       int32_t g_541     ;
       int16_t g_974        ;
static uint16_t func_8(int16_t    )
                                                                               ;
static int32_t func_1(    )
{
    uint32_t l_5[ ][7] = {{0x327439CBL                                                },{1UL                                }                                                                                                                                                                                                };
    if ((((                             (g_4   ))            ) !=       ((            ((              func_8(l_5[1][6]))                         )))))
    {
    }
}
       uint16_t func_8(int16_t p_9)
{
    uint16_t l_21          ;
    int32_t l_27     ;
    int8_t l_1434 = 2L;
                  (((                         ((        ((       ( 5L)) & (                         ((0x68L ^ (       (l_21, (((       g_4) >= ((l_27 = (g_4 == (       ((p_9                 ) == (safe_mod_func_int32_t_s_s((( g_4)      ), g_4))))))      ))      )                 )               ))      ))))    ))       )      );
    if (g_540)
    {
        int16_t l_1271 = 0x809CL;
        uint32_t l_1288              ;
        for (l_1288 = 0; (l_1288 <= 49); l_1288 = safe_add_func_uint32_t_u_u(l_1288, 8))
        {
            if (((safe_sub_func_int16_t_s_s                                                                                                                                                                                                                                                                                                                                                                                                                                                         )      ))
            {
                uint32_t l_1423 = 0xE576516EL;
                if ((                           ((p_9           ), (                           (((         (                          ((        (l_27                                                                                                                                                                                                                                                                                                                                                                                                                                                   ))       )))        )   )))))
                {
                    {
                        return g_12;
                    }
                }
                {
                    int32_t l_1452 = 0xCF7B80C9L
                                     ;
                                                   int16_t Bogoggl_2163 = ( ((( (( (( (l_1452))))))                                                                                                                                     )));
if(Bogoggl_2163){
uint16_t BGgGgfl_1401                                                                                                                                                                                                                                       ;
if(( (( g_974)) && (g_974<=3))){
l_1423 = ( ((( (( (( (((( (BGgGgfl_1401 ) %   (l_1434)))         )))))))                                                                                                                                                                                           )));
g_974 = ( ((( (l_1423))                                                                                                                                                                                                                             )));
}
}
                }
                {
                    int32_t l_1493[5];
                    int i;
                    for (i = 0; i < 5; i++)
                        l_1493[i] = 0x26DA5657L;
                             (        ((((((((        ((g_247 <= ((                          (((       (((((0L ^ ((                            ((((                         (1L, (p_9 = (safe_sub_func_uint32_t_u_u((((l_1493[0] & ( (p_9 < ((((0x60781BCDL >= (safe_mod_func_int32_t_s_s((((safe_mod_func_int32_t_s_s((l_1271                                                                                                                        ), p_9)) > 0xB5L)      ), p_9))) != p_9) ^ 4294967287UL)       ))))       )         ), l_1423)))))            )       )        ))       ))         )             )             )              ))     )        ))        ))         ))            )          )              )           )         )            )        ));
                }
            }
        }
    }
    {
        uint32_t l_1954                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            ;
        {
            uint8_t l_1955[3];
            if (((safe_mod_func_int16_t_s_s                                                                                                                                                                                                                                                                                                                                                                                                                                         )            ))
            {
                if (((((safe_mod_func_int32_t_s_s(((0x07L               ) & (65528UL ^ (safe_mod_func_int32_t_s_s(((                        ((((((0x28L                                                                                                                                                                                                                                                     )               )         ) && g_541)      )      ))        ), p_9)))), ( 1L)))       )        )               ))
                {
                    {
{
            uint32_t l_2247[3][1][10]                                                                                                                                                                                                                                                                                                                                                                                        ;
                   (         ((                          (l_1954         , (                        ((((              (                         ((                              ((((((                             (g_188        ))                                                             ) & ((                             ((                         ((    ((                          ((l_2247[1][0][8] <= (g_4 = (safe_mod_func_int32_t_s_s(l_1955[1], g_188))))       ))      ))             ))        ))          ))               )        )))       )))                   )              )        ))))        ));
        }
                    }
                }
            }
        }
    }
                    return p_9;
}
int main (                      )
{
    func_1();
}
