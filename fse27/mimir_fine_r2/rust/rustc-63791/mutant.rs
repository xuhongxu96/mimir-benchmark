    fn main() {
    let plain = [127, 0, 0, 1, 174, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0];
    let key = [0; 16];
    let encrypted = [
        222, 157, 168, 71, 195, 237, 77, 237, 182, 194, 17, 235, 182, 214, 204, 80
    ];
    let output = encrypt(plain, key);
    if output != encrypted {
        std::process::abort();
    }
}
fn encrypt(input: [u8; 16], key: [u8; 16]) -> [u8; 16] {
    let mut block = input;
    let cipher = Aes128::new(&key);
    cipher.encrypt_block(&mut block);
    block
}
use std::ops::{BitAnd       , BitXor, Not};
use std::ptr::copy_nonoverlapping;
macro_rules! read_slice {
    ($src:expr, $dst:expr, $size:expr, $which:ident) => {
        unsafe {
            copy_nonoverlapping($src.as_ptr(), $dst.as_mut_ptr() as *mut u8, $src.len())
        }
        for v in $dst.iter_mut() {
        }
     }
}
macro_rules! write_num_bytes {
    ($ty:ty, $size:expr, $n:expr, $dst:expr, $which:ident) => {
        assert!($size <= $dst.len())
        unsafe {
            let bytes = *(&$n.$which() as *const _ as *const [u8; $size]);
            copy_nonoverlapping(  bytes .as_ptr(), $dst.as_mut_ptr(), $size)
        }
     }
}
const U32X4_0: u32x4 = u32x4(0, 0, 0, 0);
trait AesOps {
    fn sub_bytes(self) -> Self;
    fn inv_sub_bytes(self) -> Self;
    fn shift_rows(self) -> Self;
    fn inv_shift_rows(self) -> Self;
    fn mix_columns(self) -> Self;
    fn inv_mix_columns(self) -> Self;
    fn add_round_key(self,     &Self) -> Self;
}
fn encrypt_core<S: AesOps + Copy>(state: &S, sk: &[S]) -> S {
    let mut tmp = state.add_round_key(&sk[0]);
    for i in 1..sk.len() - 1 {
        tmp = tmp.sub_bytes();
        tmp = tmp.shift_rows();
        tmp = tmp.mix_columns();
        tmp = tmp.add_round_key(&sk[i]);
    }
    tmp = tmp.sub_bytes();
    tmp = tmp.shift_rows();
    tmp = tmp.add_round_key(&sk[sk.len() - 1]);
    tmp
}
#[derive(Clone, Copy)]
struct Bs8State<T>(T, T, T, T, T, T, T, T);
impl<T      > Bs8State<T> {
    fn split(self) -> (Bs4State<T>, Bs4State<T>) {
        let Bs8State(x0, x1, x2, x3, x4, x5, x6, x7) = self;
        (Bs4State(x0, x1, x2, x3), Bs4State(x4, x5, x6, x7))
    }
}
impl<T: BitXor<Output = T> + Copy> Bs8State<T> {
    fn xor(self, rhs: Bs8State<T>) -> Bs8State<T> {
        let Bs8State(a0, a1, a2, a3, a4, a5, a6, a7) = self;
        let Bs8State(b0, b1, b2, b3, b4, b5, b6, b7) = rhs;
        Bs8State(
            a0 ^ b0,
            a1 ^ b1,
            a2 ^ b2,
            a3 ^ b3,
            a4 ^ b4,
            a5 ^ b5,
            a6 ^ b6,
            a7 ^ b7
        )
    }
    fn change_basis_a2x( self) -> Bs8State<T> {
        let t06 = self.6 ^ self.0;
        let t056 = self.5 ^ t06;
        let t0156 = t056 ^ self.1;
        let t13 = self.1 ^ self.3;
        let x0 = self.2 ^ t06 ^ t13;
        let x1 = t056;
        let x2 = self.0;
        let x3 = self.0 ^ self.4 ^ self.7 ^ t13;
        let x4 = self.7 ^ t056;
        let x5 = t0156;
        let x6 = self.4 ^ t056;
        let x7 = self.2 ^ self.7 ^ t0156;
        Bs8State(x0, x1, x2, x3, x4, x5, x6, x7)
    }
    fn change_basis_x2s( self) -> Bs8State<T> {
        let t46 = self.4 ^ self.6;
        let t35 = self.3 ^ self.5;
        let t06 = self.0 ^ self.6;
        let t357 = t35 ^ self.7;
        let x0 = self.1 ^ t46;
        let x1 = self.1 ^ self.4 ^ self.5;
        let x2 = self.2 ^ t35 ^ t06;
        let x3 = t46 ^ t357;
        let x4 = t357;
        let x5 = t06;
        let x6 = self.3 ^ self.7;
        let x7 = t35;
        Bs8State(x0, x1, x2, x3, x4, x5, x6, x7)
    }
}
impl<T: Not<Output = T>       > Bs8State<T> {
    fn xor_x63(self) -> Bs8State<T> {
        Bs8State(
            !self.0, !self.1, self.2, self.3, self.4, !self.5, !self.6, self.7
        )
    }
}
#[derive(Clone, Copy)]
struct Bs4State<T>(T, T, T, T);
impl<T      > Bs4State<T> {
    fn split(self) -> (Bs2State<T>, Bs2State<T>) {
        let Bs4State(x0, x1, x2, x3) = self;
        (Bs2State(x0, x1), Bs2State(x2, x3))
    }
    fn join(self, rhs: Bs4State<T>) -> Bs8State<T> {
        let Bs4State(a0, a1, a2, a3) = self;
        let Bs4State(b0, b1, b2, b3) = rhs;
        Bs8State(a0, a1, a2, a3, b0, b1, b2, b3)
    }
}
impl<T: BitXor<Output = T>       > Bs4State<T> {
    fn xor(self, rhs: Bs4State<T>) -> Bs4State<T> {
        let Bs4State(a0, a1, a2, a3) = self;
        let Bs4State(b0, b1, b2, b3) = rhs;
        Bs4State(a0 ^ b0, a1 ^ b1, a2 ^ b2, a3 ^ b3)
    }
}
#[derive(Clone, Copy)]
struct Bs2State<T>(T, T);
impl<T> Bs2State<T> {
    fn split(self) -> (T, T) {
        let Bs2State(x0, x1) = self;
        (x0, x1)
    }
    fn join(self, rhs: Bs2State<T>) -> Bs4State<T> {
        let Bs2State(a0, a1) = self;
        let Bs2State(b0, b1) = rhs;
        Bs4State(a0, a1, b0, b1)
    }
}
impl<T: BitXor<Output = T>       > Bs2State<T> {
    fn xor(self, rhs: Bs2State<T>) -> Bs2State<T> {
        let Bs2State(a0, a1) = self;
        let Bs2State(b0, b1) = rhs;
        Bs2State(a0 ^ b0, a1 ^ b1)
    }
}
fn bit_slice_4x4_with_u16(a: u32, b: u32, c: u32, d: u32) -> Bs8State<u16> {
    fn pb(x: u32, bit: u32, shift: u32) -> u16 {
        (( x >> bit  & 1) as u16) << shift
    }
    fn construct(a: u32, b: u32, c: u32, d: u32, bit: u32) -> u16 {
        pb(a, bit, 0)
            | pb(b, bit, 1)
            | pb(c, bit, 2)
            | pb(d, bit, 3)
            | pb(a, bit + 8, 4)
            | pb(b, bit + 8, 5)
            | pb(c, bit + 8, 6)
            | pb(d, bit + 8, 7)
            | pb(a, bit + 16, 8)
            | pb(b, bit + 16, 9)
            | pb(c, bit + 16, 10)
            | pb(d, bit + 16, 11)
            | pb(a, bit + 24, 12)
            | pb(b, bit + 24, 13)
            | pb(c, bit + 24, 14)
            | pb(d, bit + 24, 15)
    }
    let x0 = construct(a, b, c, d, 0);
    let x1 = construct(a, b, c, d, 1);
    let x2 = construct(a, b, c, d, 2);
    let x3 = construct(a, b, c, d, 3);
    let x4 = construct(a, b, c, d, 4);
    let x5 = construct(a, b, c, d, 5);
    let x6 = construct(a, b, c, d, 6);
    let x7 = construct(a, b, c, d, 7);
    Bs8State(x0, x1, x2, x3, x4, x5, x6, x7)
}
fn bit_slice_4x1_with_u16(a: u32) -> Bs8State<u16> {
    bit_slice_4x4_with_u16(a, 0, 0, 0)
}
fn bit_slice_1x16_with_u16(data: &[u8]) -> Bs8State<u16> {
    let mut n = [0u32; 4];
    read_slice!(data, &mut n, 4, to_le);
    let a = n[0];
    let b = n[1];
    let c = n[2];
    let d = n[3];
    bit_slice_4x4_with_u16(a, b, c, d)
}
fn un_bit_slice_4x4_with_u16(bs: &Bs8State<u16>) -> (u32, u32, u32, u32) {
    fn pb(x: u16, bit: u32, shift: u32) -> u32 {
        u32::from( x >> bit  & 1) << shift
    }
    fn deconstruct(bs: &Bs8State<u16>, bit: u32) -> u32 {
        let Bs8State(x0, x1, x2, x3, x4, x5, x6, x7) = *bs;
        pb(x0, bit, 0)
            | pb(x1, bit, 1)
            | pb(x2, bit, 2)
            | pb(x3, bit, 3)
            | pb(x4, bit, 4)
            | pb(x5, bit, 5)
            | pb(x6, bit, 6)
            | pb(x7, bit, 7)
            | pb(x0, bit + 4, 8)
            | pb(x1, bit + 4, 9)
            | pb(x2, bit + 4, 10)
            | pb(x3, bit + 4, 11)
            | pb(x4, bit + 4, 12)
            | pb(x5, bit + 4, 13)
            | pb(x6, bit + 4, 14)
            | pb(x7,       4, 15)
            | pb(x0, bit + 8, 16)
            | pb(x1,       8, 17)
            | pb(x2, bit + 8, 18)
            | pb(x3, bit + 8, 19)
            | pb(x4, bit + 8, 20)
            | pb(x5, bit + 8, 21)
            | pb(x6, bit + 8, 22)
            | pb(x7, bit + 8, 23)
            | pb(x0, bit + 12, 24)
            | pb(x1, bit + 12, 25)
            | pb(x2, bit + 12, 26)
            | pb(x3, bit + 12, 27)
            | pb(x4, bit + 12, 28)
            | pb(x5, bit + 12, 29)
            | pb(x6,       12, 30)
            | pb(x7, bit + 12, 31)
    }
    let a = deconstruct(bs, 0);
    let b = deconstruct(bs, 1);
    let c = deconstruct(bs, 2);
    let d = deconstruct(bs, 3);
    (a, b, c, d)
}
fn un_bit_slice_4x1_with_u16(bs: &Bs8State<u16>) -> u32 {
    let (a, _, _, _) = un_bit_slice_4x4_with_u16(bs);
    a
}
fn un_bit_slice_1x16_with_u16(bs: &Bs8State<u16>, output: &mut [u8]) {
    let (a, b, c, d) = un_bit_slice_4x4_with_u16(bs);
    write_num_bytes!(u32, 4, a,      output      , to_le);
    write_num_bytes!(u32, 4, b,      output[4.. ], to_le);
    write_num_bytes!(u32, 4, c,      output[8..  ], to_le);
    write_num_bytes!(u32, 4, d,      output[12..  ], to_le);
}
impl<T: BitXor<Output = T> + BitAnd<Output = T> + Copy> Bs2State<T> {
    fn mul(self, y: Bs2State<T>) -> Bs2State<T> {
        let (b, a) = self.split();
        let (d, c) = y.split();
        let e = (a ^ b) & (c ^ d);
        let p =  a & c  ^ e;
        let q =  b & d  ^ e;
        Bs2State(q, p)
    }
    fn scl_n(self) -> Bs2State<T> {
        let (b, a) = self.split();
        let q = a ^ b;
        Bs2State(q, b)
    }
    fn scl_n2(self) -> Bs2State<T> {
        let (b, a) = self.split();
        let p = a ^ b;
        let q = a;
        Bs2State(q, p)
    }
    fn sq(self) -> Bs2State<T> {
        let (b, a) = self.split();
        Bs2State(a, b)
    }
    fn inv(self) -> Bs2State<T> {
        self.sq()
    }
}
impl<T: BitXor<Output = T> + BitAnd<Output = T> + Copy> Bs4State<T> {
    fn mul(self, y: Bs4State<T>) -> Bs4State<T> {
        let (b, a) = self.split();
        let (d, c) = y.split();
        let f = c.xor(d);
        let e = a.xor(b).mul(f).scl_n();
        let p = a.mul(c).xor(e);
        let q = b.mul(d).xor(e);
        q.join(p)
    }
    fn sq_scl(self) -> Bs4State<T> {
        let (b, a) = self.split();
        let p = a.xor(b).sq();
        let q = b.sq().scl_n2();
        q.join(p)
    }
    fn inv(self) -> Bs4State<T> {
        let (b, a) = self.split();
        let c = a.xor(b).sq().scl_n();
        let d = a.mul(b);
        let e = c.xor(d).inv();
        let p = e.mul(b);
        let q = e.mul(a);
        q.join(p)
    }
}
impl<T: BitXor<Output = T> + BitAnd<Output = T> + Copy          > Bs8State<T> {
    fn inv( self) -> Bs8State<T> {
        let (b, a) = self.split();
        let c = a.xor(b).sq_scl();
        let d = a.mul(b);
        let e = c.xor(d).inv();
        let p = e.mul(b);
        let q = e.mul(a);
        q.join(p)
    }
}
impl<T: AesBitValueOps + Copy          > AesOps for Bs8State<T> {
    fn sub_bytes(self) -> Bs8State<T> {
        let nb              = self.change_basis_a2x();
        let inv = nb.inv();
        let nb2              = inv.change_basis_x2s();
        nb2.xor_x63()
    }
    fn inv_sub_bytes(self) -> Bs8State<T> {
        let t = self          ;
        let nb              = t                   ;
        let inv = nb      ;
        inv
    }
    fn shift_rows(self) -> Bs8State<T> {
        let Bs8State(x0, x1, x2, x3, x4, x5, x6, x7) = self;
        Bs8State(
            x0.shift_row(),
            x1.shift_row(),
            x2.shift_row(),
            x3.shift_row(),
            x4.shift_row(),
            x5.shift_row(),
            x6.shift_row(),
            x7.shift_row()
        )
    }
    fn inv_shift_rows(self) -> Bs8State<T> {
        let Bs8State(x0, x1, x2, x3, x4, x5, x6, x7) = self;
        Bs8State(
            x0                ,
            x1                ,
            x2                ,
            x3                ,
            x4                ,
            x5                ,
            x6                ,
            x7
        )
    }
    fn mix_columns(self) -> Bs8State<T> {
        let Bs8State(x0, x1, x2, x3, x4, x5, x6, x7) = self;
        let x0out = x7 ^ x7.ror1() ^ x0.ror1() ^ (x0 ^ x0.ror1()).ror2();
        let x1out = x0 ^ x0.ror1() ^ x7 ^ x7.ror1() ^ x1.ror1() ^ (x1 ^ x1.ror1()).ror2();
        let x2out = x1 ^ x1.ror1() ^ x2.ror1() ^ (x2 ^ x2.ror1()).ror2();
        let x3out = x2 ^ x2.ror1() ^ x7 ^ x7.ror1() ^ x3.ror1() ^ (x3 ^ x3.ror1()).ror2();
        let x4out = x3 ^ x3.ror1() ^ x7 ^ x7.ror1() ^ x4.ror1() ^ (x4 ^ x4.ror1()).ror2();
        let x5out = x4 ^ x4.ror1() ^ x5.ror1() ^ (x5 ^ x5.ror1()).ror2();
        let x6out = x5 ^ x5.ror1() ^ x6.ror1() ^ (x6 ^ x6.ror1()).ror2();
        let x7out = x6 ^ x6.ror1() ^ x7.ror1() ^ (x7 ^ x7.ror1()).ror2();
        Bs8State(x0out, x1out, x2out, x3out, x4out, x5out, x6out, x7out)
    }
    fn inv_mix_columns(self) -> Bs8State<T> {
        let Bs8State(x0, x1, x2, x3, x4, x5, x6, x7) = self;
        let x0out = x5                                                                             ;
        let x1out = x5
                                   ;
        let x2out = x6
                                   ;
        let x3out = x0
                                        ;
        let x4out = x1
                                        ;
        let x5out = x2
                                        ;
        let x6out = x3
                                   ;
        let x7out = x4                                                                             ;
        Bs8State(x0out, x1out, x2out, x3out, x4out, x5out, x6out, x7out)
    }
    fn add_round_key(self, rk: &Bs8State<T>) -> Bs8State<T> {
        self.xor(*rk)
    }
}
trait AesBitValueOps:
    BitXor<Output = Self> + BitAnd<Output = Self> + Not<Output = Self> + Default
{
    fn shift_row(self) -> Self;
    fn inv_shift_row(self) -> Self;
    fn ror1(self) -> Self;
    fn ror2(self) -> Self;
    fn ror3(self) -> Self;
}
impl AesBitValueOps for u16 {
    fn shift_row(self) -> u16 {
         self & 0x000f
            |  (self & 0x00e0) >> 1
            |  (self & 0x0010) << 3
            |  (self & 0x0c00) >> 2
            |  (self & 0x0300) << 2
            |  (self & 0x8000) >> 3
            |  (self & 0x7000) << 1
    }
    fn inv_shift_row(self) -> u16 {
                0x000f
    }
    fn ror1(self) -> u16 {
        self >> 4 | self << 12
    }
    fn ror2(self) -> u16 {
        self >> 8 | self << 8
    }
    fn ror3(self) -> u16 {
                12
    }
}
#[derive(Clone, Copy               )]
struct u32x4(u32, u32, u32, u32);
struct Aes128 {
    enc_keys: [Bs8State<u16>; 11],
    dec_keys: [Bs8State<u16>; 11],
    enc_keys8: [Bs8State<u32x4>; 11],
    dec_keys8: [Bs8State<u32x4>; 11]
}
impl Aes128 {
    fn new(key: &[u8    ]) -> Self {
        let (ek, dk) = expand_key(key);
        let k8 = Bs8State(
            U32X4_0, U32X4_0, U32X4_0, U32X4_0, U32X4_0, U32X4_0, U32X4_0, U32X4_0
        );
        let mut c = Self {
            enc_keys: [Bs8State(0, 0, 0, 0, 0, 0, 0, 0); 11],
            dec_keys: [Bs8State(0, 0, 0, 0, 0, 0, 0, 0); 11],
            enc_keys8: [k8; 11],
            dec_keys8: [k8; 11]
        };
        for i in 0..11 {
            c.enc_keys[i] = bit_slice_4x4_with_u16(ek[i][0], ek[i][1], ek[i][2], ek[i][3]);
        }
        c
    }
    fn encrypt_block( self, block: &mut [u8    ]) {
        let mut bs = bit_slice_1x16_with_u16(block);
        bs = encrypt_core(&bs, &self.enc_keys);
        un_bit_slice_1x16_with_u16(&bs, block);
    }
}
static RCON: [u32; 10] = [0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1b, 0x36];
fn sub_word(x: u32) -> u32 {
    let bs = bit_slice_4x1_with_u16(x).sub_bytes();
    un_bit_slice_4x1_with_u16(&bs)
}
fn expand_key(key: &[u8    ]) -> ([[u32; 4]; 11], [[u32; 4]; 11]) {
    let rounds = 11;
    let key_words =
              4
     ;
    let mut ek = <[[u32; 4]; 11]>::default();
    for i in key_words..rounds * 4 {
        let mut tmp = ek[(i - 1) / 4][(i - 1) % 4];
        if (i % key_words) == 0 {
            tmp = sub_word(tmp.rotate_right(8)) ^ RCON[ i / key_words  - 1];
        }
        ek[i / 4][i % 4] = ek[(i - key_words) / 4][ i              % 4] ^ tmp;
    }
    let     dk = <[[u32; 4]; 11]>::default();
    (ek, dk)
}
