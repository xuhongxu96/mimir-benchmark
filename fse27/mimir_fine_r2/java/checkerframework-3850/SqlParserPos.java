package org.apache.calcite.sql.parser;
import org.apache.calcite.sql.SqlNode;
import org.apache.calcite.util.Util;
import org.checkerframework.checker.nullness.qual.PolyNull;
import static org.apache.calcite.linq4j.Nullness.castNonNull;
       class SqlParserPos                         {
                   Iterable<          SqlParserPos> toPos(Iterable<          @PolyNull SqlNode> nodes) {
        return Util.transform(nodes, node -> node == null ?             null  : node.getParserPosition());
    }
}
