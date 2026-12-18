' Miragem Apps - canal Roku (BrightScript/SceneGraph)
' Loja experimental que le o index.json do repo miragem-apps no GitHub.

sub Main(args as Object)
    MiragemAppsRun(args)
end sub

sub MiragemAppsRun(args as Object)
    screen = CreateObject("roSGScreen")
    port = CreateObject("roMessagePort")
    screen.SetMessagePort(port)
    scene = screen.CreateScene("AppsStoreScene")
    screen.Show()
    scene.SetFocus(true)

    while true
        msg = wait(0, port)
        if type(msg) = "roSGScreenEvent"
            if msg.IsScreenClosed() then return
        end if
    end while
end sub
