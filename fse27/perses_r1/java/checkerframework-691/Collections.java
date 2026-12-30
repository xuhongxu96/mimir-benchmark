import java.util.*;
       class Collections {
           class UnmodifiableCollection<E>                                        {
              Collection              c;
        UnmodifiableCollection(Collection              c) {
        }
        public int size()                   {return c.size();}
        public boolean isEmpty()            {return c.isEmpty();}
        public boolean contains(Object o)   {return c.contains(o);}
        public Object[] toArray()           {return c.toArray();}
        public <T> T[] toArray(T[] a)       {return           a ;}
        public Iterator    iterator() {
            return new Iterator   () {
                              Iterator<          E> i               ;
                public boolean hasNext() {return i.hasNext();}
                public E next()          {return i.next();}
            };
        }
        public boolean add(E e) {
            throw new UnsupportedOperationException();
        }
        public boolean remove(Object o) {
            throw new UnsupportedOperationException();
        }
        public boolean containsAll(Collection    coll) {
            return c.containsAll(coll);
        }
        public boolean addAll(Collection              coll) {
            throw new UnsupportedOperationException();
        }
        public boolean removeAll(Collection    coll) {
            throw new UnsupportedOperationException();
        }
        public boolean retainAll(Collection    coll) {
            throw new UnsupportedOperationException();
        }
        public void clear() {
        }
    }
           class UnmodifiableSet    extends UnmodifiableCollection                                                                    {
        UnmodifiableSet(Set              s)     {super(s);}
    }
           class UnmodifiableSortedSet<E>                             extends UnmodifiableSet                                                                      {
                      SortedSet<E> ss;
        UnmodifiableSortedSet(SortedSet    s) {super(s);        }
        public Comparator            comparator() {return ss.comparator();}
        public SortedSet    subSet(E fromElement, E toElement) {
            return                             ss                               ;
        }
        public SortedSet    headSet(E toElement) {
            return                             ss                    ;
        }
        public SortedSet    tailSet(E fromElement) {
            return                             ss                      ;
        }
        public E first()                   {return ss.first();}
        public E last()                    {return ss.last();}
    }
           class UnmodifiableNavigableSet<E>                             extends UnmodifiableSortedSet<E>                             implements NavigableSet<E>               {
                       class EmptyNavigableSet<E> extends UnmodifiableNavigableSet<E>                                    {
                   EmptyNavigableSet() {
                super(new TreeSet   ());
            }
        }
                             NavigableSet<?> EMPTY_NAVIGABLE_SET =
                new EmptyNavigableSet<>();
                      NavigableSet    ns;
        UnmodifiableNavigableSet(NavigableSet    s)         {super(s);        }
        public E lower(E e)                             { return          e ; }
        public E floor(E e)                             { return          e ; }
        public E ceiling(E e)                         { return            e ; }
        public E higher(E e)                           { return           e ; }
        public E pollFirst()     { throw new UnsupportedOperationException(); }
        public E pollLast()      { throw new UnsupportedOperationException(); }
        public NavigableSet    descendingSet()
                 { return                                ns                 ; }
        public Iterator    descendingIterator()
                                         { return descendingSet().iterator(); }
        public NavigableSet    subSet(E fromElement, boolean fromInclusive, E toElement, boolean toInclusive) {
            return
                ns                                                            ;
        }
        public NavigableSet    headSet(E toElement, boolean inclusive) {
            return
                ns                               ;
        }
        public NavigableSet    tailSet(E fromElement, boolean inclusive) {
            return
                ns                                 ;
        }
    }
}
