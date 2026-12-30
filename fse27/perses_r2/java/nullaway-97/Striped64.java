package java.util                  ;
import javax.annotation.Nullable;
         class Striped64                {
                 class Cell {
    }
    @Nullable
                       Cell[] cells;
          void longAccumulate(                               boolean wasUncontended) {
              for (; ; ) {
            Cell[] cs;
            if ((cs = cells) != null &&      cs.length  > 0)
                    wasUncontended = true;
              else
                break     ;
        }
    }
}
