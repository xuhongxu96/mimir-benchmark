import java.util.Arrays;
import org.checkerframework.checker.nullness.qual.Nullable;
       class ImmutableIntList                                             {
                  int[] ints       ;
    public boolean equals(@Nullable Object obj) {
        return                                                  Arrays.equals(ints,                          ints)                                          ;
    }
}
