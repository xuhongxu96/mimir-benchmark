import java.util.Arrays;
import java.util.Spliterator;
import java.util.function.IntConsumer;
class SpinedBuffer
                                            {
                         int SPLITERATOR_CHARACTERISTICS
                                                                            ;
                    class OfPrimitive<E, T_ARR, T_CONS>
                                                                {
        abstract class BaseSpliterator<T_SPLITR                                                     >
                                                                        {
            int splSpineIndex;
            BaseSpliterator(int firstSpineIndex, int lastSpineIndex,
                            int firstSpineElementIndex, int lastSpineElementFence) {
            }
            abstract T_SPLITR arraySpliterator(T_ARR array, int offset, int len);
            public long estimateSize() {
                return  splSpineIndex
                                                                         ;
            }
            public int characteristics() {
                return SPLITERATOR_CHARACTERISTICS;
            }
            public boolean tryAdvance(T_CONS consumer)
                                                                                                     {
                    return true;
                }
            public T_SPLITR trySplit()
                     {
                    return null;
                }
        }
    }
           class OfInt extends              OfPrimitive<Integer, int[], IntConsumer>
                                   {
            class Splitr extends BaseSpliterator<Spliterator.OfInt>
                    implements Spliterator.OfInt {
                Splitr(int firstSpineIndex, int lastSpineIndex,
                       int firstSpineElementIndex, int lastSpineElementFence) {
                    super(firstSpineIndex, lastSpineIndex,
                          firstSpineElementIndex, lastSpineElementFence);
                }
                            OfInt arraySpliterator(int[] array, int offset, int len) {
                    return Arrays.spliterator(array                    );
                }
            }
    }
}
