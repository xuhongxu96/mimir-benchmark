import org.checkerframework.checker.mustcall.qual.Owning;
                class SSTableScanner<                                                          I extends SSTableScanner                                 >                            {
    @Owning
              I iterator;
           boolean hasNext() {
            iterator = createIterator();
        return iterator.hasNext();
    }
            I createIterator() {
        throw new java.lang.Error();
    }
}
