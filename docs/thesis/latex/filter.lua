--- Filtr pandoca, który układa treść praca.md w miejscach przewidzianych przez template.tex.

--- Nagłówki rozdziałów bez numeru i część szablonu, do której trafia ich treść. Części "skipped" LaTeX tworzy sam.
local UNNUMBERED_PARTS = {
  ["Streszczenie"] = "summary",
  ["Abstract"] = "abstract",
  ["Spis treści"] = "skipped",
  ["Bibliografia"] = "skipped",
  ["Wykaz symboli i skrótów"] = "acronyms",
}

local NO_BREAK_SPACE = "\u{00A0}"
local EN_DASH = "\u{2013}"

--- Ile mniej więcej znaków mieści się w jednym wierszu na całą szerokość tekstu.
local LINE_LENGTH = 80

--- Odstęp między kolumnami tabeli, liczony w znakach.
local COLUMN_GAP = 2

--- Mówi, czy element jest zwykłym odstępem między słowami.
local function is_gap(inline)
  return inline ~= nil and (inline.t == "Space" or inline.t == "SoftBreak")
end

--- Usuwa notatkę roboczą, czyli cały blok zaczynający się od znaku >.
local function remove_note()
  return {}
end

--- Pozwala złamać linię w długiej ścieżce albo nazwie po znakach / i _. Sam LaTeX takiej nazwy nie łamie i wypuszcza ją na margines.
local function split_code(code)
  local pieces = pandoc.Inlines({})
  for piece in code.text:gmatch("[^/_]*[/_]*") do
    if piece ~= "" then
      pieces:insert(pandoc.Code(piece, code.attr))
      if piece:match("%w[/_]+$") then
        pieces:insert(pandoc.RawInline("latex", "\\allowbreak{}"))
      end
    end
  end
  return pieces
end

--- Zwraca dla każdej kolumny długość najdłuższego tekstu i najdłuższego fragmentu, którego nie da się złamać.
local function measure_columns(tbl)
  local rows = pandoc.List({})
  rows:extend(tbl.head.rows)
  for _, body in ipairs(tbl.bodies) do
    rows:extend(body.body)
  end

  local columns = tbl.colspecs:map(function()
    return { text = 0, word = 0 }
  end)
  for _, row in ipairs(rows) do
    for i, cell in ipairs(row.cells) do
      local text = pandoc.utils.stringify(cell.contents)
      columns[i].text = math.max(columns[i].text, utf8.len(text))
      for word in text:gmatch("[^%s/_]+[/_]*") do
        columns[i].word = math.max(columns[i].word, utf8.len(word))
      end
    end
  end
  return columns
end

--- Dobiera szerokości kolumn do treści. Pandoc bierze je z liczby kresek w md, a tę ustala prettier, więc krótka kolumna obok długiej byłaby węższa od swojego nagłówka.
local function fit_columns(tbl)
  local columns = measure_columns(tbl)
  local natural, required, demand = 0, 0, 0
  for _, column in ipairs(columns) do
    natural = natural + column.text + COLUMN_GAP
    required = required + column.word + COLUMN_GAP
    demand = demand + math.sqrt(column.text - column.word)
  end

  local spare = math.max(0, LINE_LENGTH - required)
  tbl.colspecs = tbl.colspecs:map(function(colspec, i)
    if natural <= LINE_LENGTH then
      return { colspec[1], nil }
    end
    local column = columns[i]
    local width = column.word + COLUMN_GAP + spare * math.sqrt(column.text - column.word) / demand
    return { colspec[1], width / (required + spare) }
  end)
  return tbl
end

--- Wstawia cienką linię między wierszami tabeli. LaTeX przyjmie ją tylko na samym początku wiersza, dlatego trafia do pierwszej komórki.
local function separate_rows(tbl)
  tbl.bodies = tbl.bodies:map(function(body)
    for i = 2, #body.body do
      local cell = body.body[i].cells[1]
      local content = pandoc.utils.blocks_to_inlines(cell.contents)
      content:insert(1, pandoc.RawInline("latex", "\\rowrule "))
      cell.contents = { pandoc.Plain(content) }
    end
    return body
  end)
  return tbl
end

--- Układa tabelę: dobiera szerokości kolumn i rozdziela wiersze liniami.
local function format_table(tbl)
  return separate_rows(fit_columns(tbl))
end

--- Trzyma jednoliterowe słowa przy następnym wyrazie i zamienia myślnik między odstępami na półpauzę.
local function fix_typography(inlines)
  for i, inline in ipairs(inlines) do
    if inline.t == "Str" and is_gap(inlines[i + 1]) then
      if inline.text:match("^%(?[aiouwzAIOUWZ]$") then
        inlines[i + 1] = pandoc.Str(NO_BREAK_SPACE)
      elseif inline.text == "-" and is_gap(inlines[i - 1]) then
        inlines[i - 1] = pandoc.Str(NO_BREAK_SPACE)
        inlines[i] = pandoc.Str(EN_DASH)
      end
    end
  end
  return inlines
end

--- Usuwa z nagłówka podaną liczbę początkowych elementów, np. numer i odstęp po nim.
local function drop_prefix(header, count)
  for _ = 1, count do
    header.content:remove(1)
  end
end

--- Usuwa ręczny numer z nagłówka i mówi, czy go znalazł. Numery nadaje LaTeX.
local function strip_number(header)
  local first = header.content[1]
  if first ~= nil and first.t == "Str" and first.text:match("^%d+%.[%d.]*$") then
    drop_prefix(header, 2)
    return true
  end
  return false
end

--- Zamienia nagłówek załącznika na makro szablonu, które samo dodaje słowo Załącznik i literę.
local function appendix_heading(header)
  drop_prefix(header, 4)
  local inlines = pandoc.Inlines({ pandoc.RawInline("latex", "\\clearpage\\appendix{") })
  inlines:extend(header.content)
  inlines:insert(pandoc.RawInline("latex", "}\\label{" .. header.identifier .. "}"))
  return pandoc.Plain(inlines)
end

--- Rozdziela dokument na części szablonu. Nieznany nagłówek rozdziału przerywa budowanie, żeby jego treść nie zniknęła z PDF.
local function split_document(doc)
  local parts = { chapters = pandoc.Blocks({}), appendices = pandoc.Blocks({}) }
  for _, name in pairs(UNNUMBERED_PARTS) do
    parts[name] = pandoc.Blocks({})
  end

  local current = "chapters"
  for _, block in ipairs(doc.blocks) do
    if block.t == "Header" and block.level == 1 then
      doc.meta.title = pandoc.MetaInlines(block.content)
    elseif block.t == "Header" and block.level == 2 then
      local title = pandoc.utils.stringify(block)
      if strip_number(block) then
        current = "chapters"
        block.level = 1
        parts.chapters:insert(pandoc.RawBlock("latex", "\\clearpage"))
        parts.chapters:insert(block)
      elseif title:match("^Załącznik %u%. ") then
        current = "appendices"
        parts.appendices:insert(appendix_heading(block))
      elseif UNNUMBERED_PARTS[title] ~= nil then
        current = UNNUMBERED_PARTS[title]
      else
        error("Nieznany nagłówek rozdziału w praca.md: " .. title)
      end
    else
      if block.t == "Header" then
        strip_number(block)
        block.level = block.level - 1
      end
      parts[current]:insert(block)
    end
  end

  for _, name in ipairs({ "summary", "abstract", "acronyms", "appendices" }) do
    doc.meta[name] = pandoc.MetaBlocks(parts[name])
  end
  doc.blocks = parts.chapters
  return doc
end

return {
  { Pandoc = split_document },
  { BlockQuote = remove_note, Code = split_code, Inlines = fix_typography, Table = format_table },
}
