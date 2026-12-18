import dev.latvian.mods.rhino.*;
import java.nio.file.*;
public class T {
  public static void main(String[] a) throws Exception {
    Context cx = Context.enter();
    Scriptable scope = cx.initStandardObjects();
    String src = new String(Files.readAllBytes(Paths.get(a[0])));
    Object r = cx.evaluateString(scope, src, a[0], 1, null);
    System.out.println(String.valueOf(r));
  }
}
