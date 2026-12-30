typedef        char int8_t;
typedef short     int16_t;
typedef int int32_t;
typedef          char uint8_t;
typedef unsigned           uint16_t;
typedef unsigned     uint32_t;
typedef unsigned               uint64_t;
       void
platform_main_end(uint32_t crc, int flag)
{
 printf ("checksum = %X\n", crc);
}
       uint32_t crc32_context               ;
       void
crc32_byte (        b) {
 crc32_context =
                             b         ;
}
       void
crc32_8bytes (         val)
{
 crc32_byte ( val           );
}
       void
transparent_crc (uint64_t val, char* vname, int flag)
{
 crc32_8bytes(val);
}
       int16_t g_335          ;
       int32_t g_506 = 1L;
       uint8_t g_1369        ;
       int8_t g_4689     ;
             int32_t g_5225              ;
              int8_t func_1(    )
{
    int16_t l_5913          ;
    int8_t l_6823        ;
uint8_t BGBGBdg_87 =                                                                                                                                                                              g_5225     ;
g_335 =              BGBGBdg_87                                                                                                                                                                                                                                    ;
        int32_t l_6280     ;
        int i      ;
            for (         ;  g_506      ; g_506 -= 1)
            {
int16_t BGCGCel_5913 =                                                                                                                                                                                                  g_335   ;
uint16_t BGCGCfg_172 =                                                                                                                                                                                                             g_1369                           ;
l_6823 =         BGCGCfg_172                                                                                                                                                                                                                                                                   ;
if(                 l_6823                     )
printf("l_6280=%lld\n", (long long)l_6280);
l_5913 = BGCGCel_5913;
            }
            int32_t l_6726 = 1L;
            for (i = 0; i < 10; i++)
                { while ( l_5913 > l_6726  )
l_5913 -= 1;
                                            }
            if (                                                                                                                                                                          g_4689 =                                                                                                                                                                                                                                                                                                                                                                                             l_5913                                                                                                                 )
                                            ;
            else
                                            ;
}
int main (                      )
{
    int print_hash_value = 0;
    func_1();
    transparent_crc(g_4689, "g_4689", print_hash_value);
    platform_main_end(crc32_context               , print_hash_value);
    return 0;
}
