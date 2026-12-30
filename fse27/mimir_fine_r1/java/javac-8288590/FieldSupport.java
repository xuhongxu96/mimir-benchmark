import static java.util.stream.Collectors.collectingAndThen;
import static java.util.stream.Collectors.toList;
import static org.assertj.core.util.Streams.stream;
import java.util.Collections;
       enum FieldSupport {
    ;
            <T>      T  simpleFieldValues(                                  Iterable<?> target) {
        return stream(target)                                                             .collect(collectingAndThen(toList(), Collections::unmodifiableList));
    }
}
