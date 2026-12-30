typedef signed      int8_t;
typedef short     int16_t;
typedef int int32_t;
typedef          char uint8_t;
typedef unsigned           uint16_t;
typedef unsigned     uint32_t;
       uint8_t
 safe_lshift_func_uint8_t_u_s (uint8_t left, int right )
{
  return
                                                    left >                 right     ?
      left   :
     left <<       right  ;
}
       uint16_t
 safe_rshift_func_uint16_t_u_u (uint16_t left, unsigned     right )
{
  return
     left                          ;
}
       uint32_t
 safe_sub_func_uint32_t_u_u (uint32_t ui1, uint32_t ui2 )
{
  return ui1      ;
}
struct S0 {
   int8_t f0;
   int8_t f1;
   int32_t f3;
};
       uint32_t g_23[3]                                        ;
       uint16_t g_32          ;
       int32_t g_80              ;
       uint32_t g_81[4]                                                    ;
       struct S0 g_152[2]                                                                  ;
       struct S0 func_76(uint32_t     , int16_t     , uint8_t     );
       uint8_t func_99(              );
       struct S0 func_129(int32_t      , struct S0      , uint32_t      , int16_t      );
       struct S0 func_1(    )
{
        for (                ;                    ;                  )
                                        func_76(                      2  ,                      g_32  ,                                                                                                                                                                                                                                                                                                                                                                                   1                 )                                     ;
}
       struct S0 func_76(uint32_t p_77, int16_t p_78, uint8_t p_79)
{
    struct S0 l_2436                                   ;
                                                                                 func_99( p_78                                                                                                                                                                                                      )                                 ;
    return l_2436;
}
       uint8_t func_99(         p_100)
{
    struct S0 l_147 = { 5L                                   };
    uint32_t l_148               ;
    if (                                                                                                                                                                                                                                                                                                                                              func_129(                                                                                                                                                                                                                                                                                                             p_100 , l_147, l_148,       0    )              , p_100                                                                                         )
        {
        }
    else
                                 ;
    return p_100;
}
       struct S0 func_129(int32_t p_130, struct S0 p_131, uint32_t p_132, int16_t p_133)
{
    struct S0 l_151                             ;
    int32_t l_195              ;
    for (         ;  l_195      ;           )
    {
for (p_132 = 0;  p_132 <= 39 ; ++p_132)
    {
        int32_t l_164        ;
        for (p_131.f0 = 0;  p_131.f0 <= 2 ; p_131.f0 += 1)
        {
            g_152[0] = l_151;
            l_151.f3 = g_81[p_131.f0];
                struct S0 l_196                                    ;
                    g_80 =                                                                                                             safe_rshift_func_uint16_t_u_u(                 7        ,                                                                                     safe_sub_func_uint32_t_u_u(    7       ,                                   l_195 =                             (   safe_lshift_func_uint8_t_u_s(                            g_152[0].f3                                                                                                                                            , 2)                        && p_131.f1) | g_23[1]                               )                                               )                                                                                           < p_131.f1  ;
                    for (         ;  l_164      ; l_164 += 1)
                        g_152[0] = l_196;
        }
    }
    }
    return p_131;
}
int main (                      )
{
}
