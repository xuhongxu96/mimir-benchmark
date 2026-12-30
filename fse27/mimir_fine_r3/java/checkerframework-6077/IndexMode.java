import java.util.Map;
import org.apache.cassandra.index.sasi.disk.OnDiskIndexBuilder.Mode;
       class IndexMode {
                         String INDEX_IS_LITERAL_OPTION       ;
            IndexMode(Mode mode, boolean isLiteral, boolean isAnalyzed, Class analyzerClass, long maxMemBytes) {
    }
                  IndexMode getMode(                       Map<String, String> indexOptions)                               {
        Mode mode;
            mode =                                               Mode.PREFIX                                                 ;
        boolean isAnalyzed = false;
        Class analyzerClass = null;
        boolean isLiteral = false;
        try {
            String literalOption = indexOptions.get(INDEX_IS_LITERAL_OPTION);
        } catch (Exception e) {
        }
        long maxMemBytes =                                                                                   1048576L                                                                  ;
        return new IndexMode(mode, isLiteral, isAnalyzed, analyzerClass, maxMemBytes);
    }
}
