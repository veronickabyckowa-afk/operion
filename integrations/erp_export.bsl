// Example 1C:Enterprise BSL adapter. Run in a configured external processing module.
// ArrayOfProducts is an array of Structures with sku, name, stock, minimum, price.
// Adapt catalog and register mappings to the target configuration before deployment.
// SessionCookie must be obtained from POST /api/auth/login (Set-Cookie, first segment).
Function SendInventory(ArrayOfProducts, SessionCookie, Host = "127.0.0.1", Port = 8000) Export
    Writer = New JSONWriter;
    Writer.SetString();
    WriteJSON(Writer, ArrayOfProducts);
    Body = Writer.Close();
    Connection = New HTTPConnection(Host, Port);
    Request = New HTTPRequest("/api/import");
    Request.Headers.Insert("Cookie", SessionCookie);
    Request.Headers.Insert("X-Operion-Request", "1");
    Request.Headers.Insert("Content-Type", "application/json; charset=utf-8");
    Request.SetBodyFromString(Body, TextEncoding.UTF8);
    Response = Connection.Post(Request);
    If Response.StatusCode <> 200 Then
        Raise "Operion import failed: " + String(Response.StatusCode);
    EndIf;
    Return Response.GetBodyAsString();
EndFunction
