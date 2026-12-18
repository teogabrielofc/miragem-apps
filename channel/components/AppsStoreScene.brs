' =====================================================================
' Miragem Apps - loja experimental (Roku SceneGraph / BrightScript)
' Le o index.json do repo miragem-apps no GitHub, lista os apps ruins
' (Doom NDK e Miragem NDK) e mostra um popup de como baixar/instalar.
' =====================================================================

sub init()
    m.defaultStore = "https://raw.githubusercontent.com/teogabrielofc/miragem-apps/main/index.json"
    m.storeUrl = m.defaultStore
    m.repoUrl = "https://github.com/teogabrielofc/miragem-apps"
    loadCfg()

    m.storeName = "Miragem Apps"
    m.storeDesc = "Loja experimental/PoC (apps ruins) via GitHub"
    m.apps = []
    m.rows = []
    m.visibleRows = []
    m.sel = 0
    m.scroll = 0
    m.maxRows = 7
    m.modalOpen = false
    m.reqPending = false
    m.reqSeq = 0
    m.curReq = invalid
    m.curStarted = 0
    m.pumpTicks = 0
    m.loading = false
    m.loaded = false
    m.errorText = ""
    m.tvIp = "IP-DA-TV"

    m.root = m.top.findNode("root")
    res = m.top.currentDesignResolution
    if res <> invalid and res.width > 0 and res.height > 0 then
        sx = res.width / 1920.0
        sy = res.height / 1080.0
        s = sx
        if sy < s then s = sy
        m.root.scale = [s, s]
        m.root.scaleRotateCenter = [0, 0]
        if res.width <= 1280 then
            m.top.findNode("bg").uri = "pkg:/images/bg_hd.png"
        end if
    end if

    mt = m.top.findNode("modalTitle")
    mt.scale = [1.18, 1.18]
    mt.scaleRotateCenter = [0, 0]

    m.tvIp = getTvIp()

    m.task = m.top.findNode("task")
    m.task.observeField("payload", "onTaskPayload")

    m.pollTimer = CreateObject("roSGNode", "Timer")
    m.pollTimer.duration = 0.4
    m.pollTimer.repeat = true
    m.pollTimer.observeField("fire", "onPollTick")
    m.pollTimer.control = "start"
    m.top.appendChild(m.pollTimer)

    renderAll()
    m.top.setFocus(true)
    showIntro()
    loadStore()
end sub

sub loadCfg()
    raw = ReadAsciiFile("pkg:/config.json")
    if raw = invalid or raw = "" then return
    j = parseJson(raw)
    if j = invalid then return
    u = getStr(j, "store")
    if u <> "" then m.storeUrl = u
    r = getStr(j, "repo")
    if r <> "" then m.repoUrl = r
end sub

function getTvIp() as String
    ip = ""
    di = CreateObject("roDeviceInfo")
    if di <> invalid then
        addrs = di.GetIPAddrs()
        if addrs <> invalid then
            for each k in addrs
                v = addrs[k]
                if ip = "" and v <> invalid and v <> "127.0.0.1" and Instr(1, v, ":") = 0 then
                    ip = v
                end if
            end for
        end if
    end if
    if ip = "" then ip = "IP-DA-TV"
    return ip
end function

' ---------------------------------------------------------------- helpers

function getStr(o as Object, k as String) as String
    if o = invalid then return ""
    if type(o) <> "roAssociativeArray" then return ""
    if not o.DoesExist(k) then return ""
    v = o[k]
    if v = invalid then return ""
    return v
end function

function addCacheBust(url as String) as String
    ts = Str(CreateObject("roDateTime").AsSeconds()).Trim()
    if Instr(1, url, "?") > 0 then return url + "&_=" + ts
    return url + "?_=" + ts
end function

function clip(s as String, n as Integer) as String
    if Len(s) <= n then return s
    return Left(s, n - 1) + "~"
end function

function storeBase() as String
    u = m.storeUrl
    i = Instr(1, u, "index.json")
    if i > 0 then return Left(u, i - 1)
    return "https://raw.githubusercontent.com/teogabrielofc/miragem-apps/main/"
end function

' ---------------------------------------------------------------- UI

sub renderAll()
    t = m.top.findNode("viewTitle")
    s = m.top.findNode("viewSub")
    st = m.top.findNode("status")
    f = m.top.findNode("footer")
    if t <> invalid then t.text = "Apps ruins (PoC)"
    if s <> invalid then s.text = "Fonte: " + m.storeUrl
    if st <> invalid then
        if m.loading then
            st.text = "Buscando index.json no GitHub..."
        else if m.errorText <> "" then
            st.text = "ERRO: " + m.errorText
        else
            st.text = "Catálogo carregado: " + Str(m.apps.Count()).Trim() + " apps ruins/experimentais"
        end if
    end if
    if f <> invalid then
        f.text = "GitHub: " + m.repoUrl
    end if
    updateHints()
    renderRows()
end sub

sub renderRows()
    rg = m.top.findNode("rows")
    clearChildren(rg)
    m.visibleRows = []
    em = m.top.findNode("empty")
    n = m.rows.Count()
    if n = 0 then
        em.visible = true
        if m.loading then
            em.text = "Carregando a lista do GitHub..."
        else
            em.text = "Nenhum app para mostrar. Pressione Replay para tentar de novo. Se o GitHub nao responder, adicione o repo na Loja do Miragem (portal :8090) ou baixe os ZIPs direto do repositorio."
        end if
        return
    end if
    em.visible = false
    if m.sel < 0 then m.sel = 0
    if m.sel > n - 1 then m.sel = n - 1
    if m.scroll > m.sel then m.scroll = m.sel
    if m.sel > m.scroll + m.maxRows - 1 then m.scroll = m.sel - m.maxRows + 1
    if m.scroll < 0 then m.scroll = 0
    if m.scroll > n - m.maxRows then m.scroll = n - m.maxRows
    if m.scroll < 0 then m.scroll = 0
    for local = 0 to m.maxRows - 1
        idx = m.scroll + local
        if idx >= n then exit for
        r = m.rows[idx]
        node = CreateObject("roSGNode", "AppsRow")
        node.translation = [0, local * 86]
        node.title = r.title
        node.subtitle = r.subtitle
        node.action = r.action
        node.accent = r.accent
        foc = false
        if not m.modalOpen then
            if idx = m.sel then foc = true
        end if
        node.focused = foc
        rg.appendChild(node)
        m.visibleRows.Push(node)
    end for
end sub

sub clearChildren(g as Object)
    if g = invalid then return
    while g.getChildCount() > 0
        g.removeChild(g.getChild(0))
    end while
end sub

sub updateFocusVisual()
    for i = 0 to m.visibleRows.Count() - 1
        idx = m.scroll + i
        foc = false
        if not m.modalOpen then
            if idx = m.sel then foc = true
        end if
        m.visibleRows[i].focused = foc
    end for
end sub

sub updateHints()
    h = m.top.findNode("hints")
    if h = invalid then return
    if m.modalOpen then
        h.text = "OK/Back fecha o popup"
    else
        h.text = "Cima/Baixo escolhe · OK detalhes · Replay recarrega do GitHub"
    end if
end sub

sub showModal(title as String, body as String, hint as String)
    m.top.findNode("modalTitle").text = title
    m.top.findNode("modalBody").text = body
    if hint = "" then hint = "OK/Back fecha"
    m.top.findNode("modalHint").text = hint
    m.top.findNode("modal").visible = true
    m.modalOpen = true
    updateHints()
    updateFocusVisual()
end sub

sub closeModal()
    m.top.findNode("modal").visible = false
    m.modalOpen = false
    updateHints()
    updateFocusVisual()
end sub

sub showIntro()
    body = "Loja experimental lida do GitHub (" + m.repoUrl + ")."
    body = body + Chr(10) + Chr(10) + "Os apps aqui sao RUINS/PoC: Doom NDK e Miragem NDK sao"
    body = body + " experimentais e limitados (sem YouTube/DRM, podem travar)."
    body = body + " Exigem root + superroot e nada de flash/MTD."
    body = body + Chr(10) + Chr(10) + "Como baixar e instalar:"
    body = body + Chr(10) + "1) Baixe o ZIP no GitHub ou adicione o index.json na Loja"
    body = body + " do Miragem (portal :8090)."
    body = body + Chr(10) + "2) Instale pela Loja escolhendo um slot oculto ou um app que"
    body = body + " ja existe, ou no PC: apps.sh install <id> [slot]."
    body = body + Chr(10) + "3) Canal dev / portal do dev: http://" + m.tvIp + "/plugin_install"
    body = body + " (Digest rokudev) recebe o canal dev; para os apps NDK use"
    body = body + " apps.sh install <id> dev (root+superroot)."
    body = body + Chr(10) + Chr(10) + "Cima/Baixo escolhe · OK detalhes · Replay recarrega."
    showModal("Miragem Apps - apps ruins", body, "OK/Back fecha este popup")
end sub

' ---------------------------------------------------------------- HTTP

sub loadStore()
    if m.reqPending then return
    m.loading = true
    m.errorText = ""
    renderAll()
    m.reqSeq = m.reqSeq + 1
    rid = Str(m.reqSeq).Trim()
    m.curReq = { id: rid, tag: "store" }
    m.reqPending = true
    m.task.reqId = rid
    m.task.url = addCacheBust(m.storeUrl)
    m.task.method = "GET"
    m.task.body = ""
    m.curStarted = CreateObject("roDateTime").AsSeconds()
    m.task.control = "RUN"
end sub

sub onTaskPayload()
    handleTaskResult()
end sub

sub handleTaskResult()
    if not m.reqPending then return
    req = m.curReq
    if req = invalid then return
    res = m.task.payload
    if res = invalid then return
    if res.reqId <> req.id then return
    m.reqPending = false
    m.curReq = invalid
    m.pumpTicks = 2
    processResponse(req, res)
end sub

sub onPollTick()
    if m.reqPending then
        sec = CreateObject("roDateTime").AsSeconds()
        if sec - m.curStarted > 14 then
            req = m.curReq
            m.reqPending = false
            m.curReq = invalid
            m.pumpTicks = 2
            res = { reqId: req.id, ok: false, status: 0, body: "", error: "timeout (app)", url: m.storeUrl }
            processResponse(req, res)
        end if
    else
        handleTaskResult()
    end if
end sub

sub processResponse(req as Object, res as Object)
    m.loading = false
    m.loaded = true
    m.apps = []
    if res.ok then
        j = parseJson(res.body)
        if j = invalid or type(j) <> "roAssociativeArray" then
            m.errorText = "index.json invalido"
            buildRows()
            renderAll()
            showModal("Resposta invalida", "O GitHub respondeu, mas o index.json nao e JSON valido." + Chr(10) + Chr(10) + "URL: " + m.storeUrl, "OK/Back fecha")
            return
        end if
        nm = getStr(j, "name")
        if nm <> "" then m.storeName = nm
        desc = getStr(j, "description")
        if desc <> "" then m.storeDesc = desc
        if j.apps <> invalid and type(j.apps) = "roArray" then
            for each a in j.apps
                if a <> invalid and type(a) = "roAssociativeArray" then
                    aid = getStr(a, "id")
                    if aid <> "" then m.apps.Push(a)
                end if
            end for
        end if
        m.errorText = ""
    else
        if res.error <> "" then
            m.errorText = res.error
        else
            m.errorText = "HTTP " + Str(res.status).Trim()
        end if
        buildRows()
        renderAll()
        body = "Nao consegui baixar o catalogo do GitHub."
        body = body + Chr(10) + Chr(10) + "Erro: " + m.errorText
        body = body + Chr(10) + "URL: " + m.storeUrl
        body = body + Chr(10) + Chr(10) + "Confira a internet da TV. Voce tambem pode"
        body = body + " baixar os ZIPs direto do GitHub (" + m.repoUrl + ")"
        body = body + " e instalar pela Loja do Miragem (portal :8090) ou apps.sh."
        body = body + Chr(10) + Chr(10) + "Replay tenta de novo."
        showModal("Falha ao carregar", body, "OK/Back fecha")
    end if
    buildRows()
    renderAll()
end sub

sub buildRows()
    m.rows = []
    for each a in m.apps
        aid = getStr(a, "id")
        nm = getStr(a, "name")
        if nm = "" then nm = aid
        ver = getStr(a, "version")
        subtxt = getStr(a, "subtitle")
        pkg = getStr(a, "package")
        if subtxt = "" then subtxt = getStr(a, "description")
        if ver <> "" then subtxt = "v" + ver + " · " + subtxt
        if pkg <> "" then subtxt = subtxt + " · " + pkg
        m.rows.Push({ title: nm + "  [RUIM/PoC]", subtitle: clip(subtxt, 86), action: "Detalhes", tag: "app", app: a, accent: "0xFF5C43FF" })
    end for
    if m.apps.Count() = 0 then
        if not m.loading then
            m.rows.Push({ title: "Nenhum app no catalogo", subtitle: "Veja o erro acima ou tente Replay", action: "", tag: "none", app: invalid, accent: "0x8A7C93FF" })
        end if
    end if
    m.rows.Push({ title: "Recarregar do GitHub", subtitle: clip(m.storeUrl, 86), action: "Atualizar", tag: "reload", app: invalid, accent: "0xE3B657FF" })
    if m.sel > m.rows.Count() - 1 then m.sel = 0
end sub

sub activateRow(idx as Integer)
    if idx < 0 or idx >= m.rows.Count() then return
    r = m.rows[idx]
    if r.tag = "reload" then
        loadStore()
        return
    end if
    if r.tag = "app" and r.app <> invalid then
        showApp(r.app)
    end if
end sub

sub showApp(a as Object)
    nm = getStr(a, "name")
    aid = getStr(a, "id")
    ver = getStr(a, "version")
    desc = getStr(a, "description")
    warn = getStr(a, "warning")
    pkg = getStr(a, "package")
    url = getStr(a, "url")
    if url = "" and pkg <> "" then url = "packages/" + pkg
    md5 = getStr(a, "md5")
    hint = getStr(a, "target_hint")
    pkgUrl = storeBase() + url
    body = "ID: " + aid + " · v" + ver + " · app RUIM/experimental (PoC)"
    body = body + Chr(10) + Chr(10) + desc
    body = body + Chr(10) + Chr(10) + "Aviso: " + warn
    body = body + Chr(10) + Chr(10) + "Pacote: " + pkg + " · MD5: " + md5
    body = body + Chr(10) + "GitHub (baixar): " + pkgUrl
    body = body + Chr(10) + Chr(10) + "Como instalar:"
    body = body + Chr(10) + "1) Baixe o ZIP acima ou adicione o repo na Loja do Miragem (portal :8090)."
    body = body + Chr(10) + "2) No PC: ROKU_HOST=<tv> bash tools/apps.sh install " + aid + " [slot]"
    body = body + Chr(10) + "3) No seletor da Loja/apps.sh escolha um slot oculto ou um app existente (reversivel no remove)."
    body = body + Chr(10) + "4) Canal dev / portal do dev: http://" + m.tvIp + "/plugin_install (Digest rokudev)"
    body = body + " ou apps.sh install " + aid + " dev; root+superroot obrigatorios."
    body = body + Chr(10) + hint
    showModal(clip(nm, 22) + " - instalar", body, "OK/Back fecha · Replay recarrega")
end sub

' ---------------------------------------------------------------- input

function onKeyEvent(key as String, press as Boolean) as Boolean
    if not press then return false
    if m.modalOpen then
        if key = "OK" or key = "back" then
            closeModal()
        end if
        return true
    end if
    if key = "replay" then
        loadStore()
        return true
    end if
    if key = "up" then
        if m.sel > 0 then
            m.sel = m.sel - 1
            renderRows()
            updateFocusVisual()
        end if
        return true
    end if
    if key = "down" then
        if m.sel < m.rows.Count() - 1 then
            m.sel = m.sel + 1
            renderRows()
            updateFocusVisual()
        end if
        return true
    end if
    if key = "OK" then
        activateRow(m.sel)
        return true
    end if
    if key = "back" then return false
    return false
end function
