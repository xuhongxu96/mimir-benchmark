import java.util.function.IntConsumer;
class SpinedBuffer
                                            {
                    class OfPrimitive<E, T_ARR, T_CONS>
                                                                {
        abstract class BaseSpliterator<T_SPLITR                                                     >
                                                                        {
            BaseSpliterator(int firstSpineIndex, int lastSpineIndex,
                            int firstSpineElementIndex, int lastSpineElementFence) {
            }
            abstract void arrayForOne(T_ARR array, int index, T_CONS consumer);
        }
    }
           class OfInt extends              OfPrimitive<Integer, int[], IntConsumer>
                                   {
            class Splitr extends BaseSpliterator<            OfInt>
                                                 {
                Splitr(int firstSpineIndex, int lastSpineIndex,
                       int firstSpineElementIndex, int lastSpineElementFence) {
                    super(firstSpineIndex, lastSpineIndex,
                          firstSpineElementIndex, lastSpineElementFence);
                }
                void arrayForOne(int[] array, int index, IntConsumer consumer) {
                }
            }
    }
}
