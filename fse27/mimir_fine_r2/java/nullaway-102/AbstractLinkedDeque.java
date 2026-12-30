package com.github.benmanes.caffeine.cache;
import javax.annotation.Nullable;
abstract class AbstractLinkedDeque<E>                               implements LinkedDeque    {
    @Nullable
    E first;
    public PeekingIterator    iterator() {
        return new AbstractLinkedIterator(first)
         ;
    }
             class AbstractLinkedIterator implements PeekingIterator    {
        AbstractLinkedIterator(          E start) {
        }
        public boolean hasNext() {
            throw new java.lang.Error();
        }
        public E next() {
            throw new java.lang.Error();
        }
    }
}
