typedef        char int8_t;
typedef short     int16_t;
typedef int int32_t;
typedef long long     int64_t;
typedef          char uint8_t;
typedef unsigned           uint16_t;
typedef unsigned     uint32_t;
typedef          long long     uint64_t;
       int16_t
(safe_sub_func_int16_t_s_s)(int16_t si1, int16_t si2 )
{
  return
    (si1      );
}
                int8_t g_14 = 0x83L;
       uint64_t g_71                         ;
       int32_t g_72     ;
       uint32_t g_81      ;
                uint32_t g_100              ;
       uint8_t g_156        ;
       uint64_t g_1052                       ;
       int32_t func_2(int32_t    );
       int16_t func_12(int64_t     );
       int8_t func_28(int32_t     , uint64_t     , uint32_t     , uint8_t     , uint8_t     );
              int16_t func_44(int16_t     );
              int32_t func_46(uint32_t     , uint64_t     );
              uint16_t func_1(    )
{
    uint16_t l_15 = 0xFD94L;
             func_2(( (((safe_sub_func_int16_t_s_s(      ((func_12((g_14        ))                                                                                                                                                                                                                                                                                                           )                    ), l_15))               ) == l_15)));
}
       int32_t func_2(        p_3)
{
}
       int16_t func_12(int64_t p_13)
{
    if (g_14)
    {
        int32_t l_16 = 0x790E8648L;
               (       ((                          ((                           (((func_28(p_13, p_13, p_13,        (p_13, ((((l_16 <=        (((( (                         (func_44(l_16)                                                                            )))       )        )      ))        )       )       )      ), p_13)        )           )   ))      ))                            )          );
    }
    return p_13;
}
       int8_t func_28(int32_t p_29, uint64_t p_30, uint32_t p_31, uint8_t p_32, uint8_t p_33)
{
    uint32_t l_721 = 0x6FB6BC49L;
    int32_t l_725 = ( 1L);
    uint32_t l_1133 = 0x572B1976L;
    int32_t l_1768 = 1L;
    uint8_t l_1845 = 0x93L;
    {
        int64_t l_705 = (-1L);
                               uint32_t backup_36_60549_14755_l_883 = ( ((( ((g_71       ) )                                                                                                                  ))));
if(!((g_71 < backup_36_60549_14755_l_883))){
                                   if ((g_71               ))
g_71 = (~(((-((~(((-(l_705)) ^ (l_721 | g_81))   ) *  ~  ( (( ((l_725        )))))                                                                                                                                                                                                                                                                   ))))));
                               uint8_t backup_48_60577_88812_g_156 = ( (((l_721                        )                                                                                )));
uint32_t backup_51_60577_11968_g_100 = ( ((( ((g_100         ) )                                                                                                                                                                                                                  ))));
if(((( ((l_1133                              ))                                  )                                                 )                                                                                                                                                     )){
g_100 = ( ((( (( ((g_156         )) ) ||  (~ (~((( (((( ((backup_48_60577_88812_g_156                                                                             )))        )                                                                          ))) * (( ((backup_51_60577_11968_g_100                              ))) && ((-(l_721)) & g_1052)))))))             ))));
}
uint64_t backup_58_60577_65832_g_71                                                                                                                                                                                                                                                                                                                   ;
int32_t backup_59_60577_43683_l_1768                                                                                                                                                                                                                                                                                                                          ;
if(((l_1133         )                                                                                                                                             )){
backup_58_60577_65832_g_71 = g_71;
backup_59_60577_43683_l_1768 = l_1768;
l_1133 = (~((( ((((( (( (g_71))))                   )                                                                                                                         )              ))) && ((g_72                                    )                                                                                                        ))));
if((( (((backup_59_60577_43683_l_1768   ) && (l_1133 > backup_58_60577_65832_g_71)))                                                                                     )                                                                                                                  )){
printf("l_1845=%llu\n", (         long long)l_1845);
}
}
}
    }
}
              int16_t func_44(int16_t p_45)
{
                       func_46(( ((p_45                                                                                                                                                                                                                                                                                                                                                                                                                               )       )), p_45);
    return g_71;
}
              int32_t func_46(uint32_t p_47, uint64_t p_48)
{
    g_71 = p_47;
}
int main (    )
{
    func_1();
}
