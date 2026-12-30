typedef signed      int8_t;
typedef short     int16_t;
typedef int int32_t;
typedef unsigned      uint8_t;
typedef unsigned           uint16_t;
typedef unsigned     uint32_t;
       int8_t
 safe_add_func_int8_t_s_s (int8_t si1, int8_t si2 )
{
  return
           si2 ;
}
       int8_t
 safe_lshift_func_int8_t_s_u (int8_t left, unsigned     right )
{
  return
                                   right  >= 32
                                   ;
}
       int32_t
 safe_mod_func_int32_t_s_s (int32_t si1, int32_t si2 )
{
  return
      si2 == 0  ||   si1                     &&  si2            ?
      si1   :
     si1 % si2 ;
}
       uint8_t
 safe_add_func_uint8_t_u_u (uint8_t ui1, uint8_t ui2 )
{
  return       ui2;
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
       int32_t g_22              ;
       int8_t g_83        ;
       uint16_t g_315          ;
       uint32_t g_540 = 0x03F238A4L;
static uint16_t func_8(int16_t    );
static int32_t func_15(uint32_t     , int8_t     , uint32_t     , uint32_t     , uint32_t     );
static int8_t func_35(int8_t     , int16_t     , int32_t     , int32_t     );
static int32_t func_46(int8_t     );
static int32_t func_1(    )
{
    uint32_t l_5[6][7] =                                                                {1UL                                }                                                                                                                                                                                                 ;
    if (                                                                                              func_8(l_5[1][6])                              )
                                     ;
    else
         ;
}
       uint16_t func_8(int16_t p_9)
{
    uint16_t l_21 = 0xEB38L;
    int32_t l_27     ;
    int8_t l_28 = 0x24L;
                                                                                                               func_15(l_21,                     l_27 =                                             safe_mod_func_int32_t_s_s(          p_9 , g_4)                    , l_21, g_4, l_28)                                                ;
    if (g_540)
    {
        int16_t l_1271 = 0x809CL;
        uint32_t l_1288              ;
        for (l_1288 = 0;  l_1288 <= 49 ; l_1288 = safe_add_func_uint32_t_u_u(l_1288, 8))
        {
                uint32_t l_1423 = 0xE576516EL;
                int32_t l_1424              ;
                if ( safe_lshift_func_int8_t_s_u( p_9            ,                                l_1424 =                                                                                               safe_add_func_int8_t_s_s(        6                  , p_9)                                                                                                                                                                                                                                                                                                                                                               ) )
                    if (p_9)
                                                    ;
                    else
                        return g_12;
                else
                {
l_1423 =                                                   l_1424                                                                                                                                                                                                     ;
                    if (  l_27 )
                        g_22 =  safe_mod_func_int32_t_s_s( g_4                                                                                                                                                                         , 0xE13E9B49L) ;
                }
                                                                                                                                                                                  p_9 =  safe_sub_func_uint32_t_u_u(                            0x60781BCDL >=  safe_mod_func_int32_t_s_s(   safe_mod_func_int32_t_s_s( l_1271                                                                                                                         , p_9)  > 0xB5L        , p_9)   != p_9  ^ 4294967287UL                              , l_1423)                                                                                                                                                                                                                           ;
        }
    }
    else
    {
                if (    safe_mod_func_int32_t_s_s(                                      safe_mod_func_int32_t_s_s(                                                                                                                                                                                                                                                                                                                                  p_9                  , p_9)   ,   1L )                                  )
                        return       0    ;
                else
                                        ;
    }
                    return p_9;
}
       int32_t func_15(uint32_t p_16, int8_t p_17, uint32_t p_18, uint32_t p_19, uint32_t p_20)
{
                                       func_35(p_16, g_22, p_19, p_17)                                                                                                                                                                                                              ;
}
       int8_t func_35(int8_t p_36, int16_t p_37, int32_t p_38, int32_t p_39)
{
                         func_46(g_4)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    ;
}
       int32_t func_46(       p_47)
{
    int32_t l_309 = 0x5E625162L;
    if (                               (g_315 =                            p_47        ) >=  safe_add_func_uint8_t_u_u(                               l_309                                                         ,                             safe_mod_func_int32_t_s_s(  1L ,  safe_add_func_uint8_t_u_u( 0xD127F73BL                  , g_22) )         )           )
            return g_83;
    else
                             ;
}
int main (                      )
{
    func_1();
}
