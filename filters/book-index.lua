-- filters/book-index.lua
-- PDF only. Inserts \index{...} after the terms listed in index-decisions/index.yml (whole book).
--
-- The filter never looks for terms: it only applies the decisions. Finding terms is the job of the index-terms skill
-- (.github/skills/index-terms), which writes index-decisions/*.yml. Only chapters (level-1 heading id `sec-ch-...`) are indexed: parts, the preface and the solutions are not.
-- Same rules as the skill's preview: prose paragraphs only (no headings, tables, figures, code, math, citations, links,
-- questions/answers/test blocks, Exercises / Question and Answer / Candidate Sections), at most one entry per term per
-- paragraph (`scope: section`: per section), the text is never altered.

if not (FORMAT:match("latex") or FORMAT:match("pdf")) then
  return {}
end

local SKIP_DIV = { questions = true, answers = true, test = true }
local SKIP_HEADING = { ["question and answer"] = true, ["exercises"] = true, ["candidate sections"] = true }
local CONTAINERS = { Emph = true, Strong = true, Quoted = true, Span = true, Underline = true, SmallCaps = true,
                     Strikeout = true, Superscript = true, Subscript = true }
local FOLD = { ["ä"]="a", ["ö"]="o", ["ü"]="u", ["é"]="e", ["è"]="e", ["ê"]="e", ["á"]="a", ["à"]="a", ["í"]="i",
               ["ó"]="o", ["ú"]="u", ["ç"]="c", ["ñ"]="n", ["ï"]="i", ["â"]="a", ["î"]="i", ["ô"]="o", ["û"]="u",
               ["ø"]="o", ["å"]="a", ["ß"]="ss" }

local function lower(s) return pandoc.text.lower(s) end

-- Quarto renders the whole book as one document, so the chapter is read from its level-1 heading: `sec-ch-<stem with - for _>`.
local function stem_of_header(block)
  local id = block.identifier or ""
  local name = id:match("^sec%-ch%-(.+)$")
  return name and name:gsub("%-", "_") or nil
end

local function read_file(path)
  for _, prefix in ipairs({ "", "../" }) do
    local f = io.open(prefix .. path, "r")
    if f then
      local s = f:read("*a")
      f:close()
      return s
    end
  end
end

-- "key" with a sort key when it has non-ASCII characters, and LaTeX specials escaped in the displayed text
local function escape(s)
  s = s:gsub("[&%%$#_{}]", function(c) return "\\" .. c end)
  return (s:gsub("[!@|\"]", ""))
end

local function entry(key)
  local folded = key
  for from, to in pairs(FOLD) do folded = folded:gsub(from, to) end
  if folded == key then return escape(key) end
  return escape(folded) .. "@" .. escape(key)
end

local function strip_punct(s)
  s = s:gsub("^[^%w\128-\255]+", "")
  s = s:gsub("[^%w\128-\255]+$", "")
  return lower(s)
end

local function words_of(variant)
  local ws = {}
  for w in variant:gmatch("%S+") do ws[#ws + 1] = lower(w) end
  return ws
end

local function plural(ws)
  local last = ws[#ws]
  if not last:match("^[a-z]+$") then return nil end
  local out = { table.unpack(ws) }
  if last:match("[sxz]$") or last:match("[cs]h$") then out[#out] = last .. "es" else out[#out] = last .. "s" end
  return out
end

-- terms: list of { key=, marker=, scope=, variants={ {w1,w2,...}, ... } }
local function load_terms()
  local text = read_file("index-decisions/index.yml")
  if not text then return {} end
  local ok, doc = pcall(pandoc.read, "---\n" .. text .. "\n---\n", "markdown")
  if not ok or not doc.meta.accepted then return {} end
  local terms = {}
  for key, spec in pairs(doc.meta.accepted) do
    local variants = {}
    local raw = type(spec) == "table" and spec.variants
    if raw and #raw > 0 then
      for _, v in ipairs(raw) do variants[#variants + 1] = pandoc.utils.stringify(v) end
    else
      variants[1] = key
    end
    local seen, vs = {}, {}
    for _, v in ipairs(variants) do
      local ws = words_of(v)
      for _, cand in ipairs({ ws, plural(ws) }) do
        if cand and #cand > 0 and not seen[table.concat(cand, " ")] then
          seen[table.concat(cand, " ")] = true
          vs[#vs + 1] = cand
        end
      end
    end
    -- longest first so that "pointwise mutual information" wins over "pointwise"
    table.sort(vs, function(a, b) return #a > #b end)
    local scope = type(spec) == "table" and spec.scope and pandoc.utils.stringify(spec.scope) or "paragraph"
    terms[#terms + 1] = { key = key, marker = "\\index{" .. entry(key) .. "}", scope = scope, variants = vs }
  end
  table.sort(terms, function(a, b) return a.key < b.key end)  -- deterministic output
  return terms
end

-- index of the last inline of a match of `words` starting at inlines[i], or nil
local function match_at(inlines, i, words)
  local j = i
  for n, w in ipairs(words) do
    local el = inlines[j]
    if not el or el.t ~= "Str" or strip_punct(el.text) ~= w then return nil end
    if n < #words then
      local sp = inlines[j + 1]
      if not sp or (sp.t ~= "Space" and sp.t ~= "SoftBreak") then return nil end
      j = j + 2
    end
  end
  return j
end

local function index_inlines(inlines, terms, seen)
  local out, i = pandoc.List(), 1
  while i <= #inlines do
    local el = inlines[i]
    local advanced = false
    if el.t == "Str" then
      for _, term in ipairs(terms) do
        if not seen[term] then
          for _, ws in ipairs(term.variants) do
            local last = match_at(inlines, i, ws)
            if last then
              for k = i, last do out:insert(inlines[k]) end
              out:insert(pandoc.RawInline("latex", term.marker))
              seen[term] = true
              i = last + 1
              advanced = true
              break
            end
          end
        end
        if advanced then break end
      end
    elseif CONTAINERS[el.t] and el.content then
      el.content = index_inlines(el.content, terms, seen)
    end
    if not advanced then
      out:insert(el)
      i = i + 1
    end
  end
  return out
end

-- one non-heading block; headings and skipped sections are handled by run()
local function process(blocks, terms, state)
  for _, block in ipairs(blocks) do
    local t = block.t
    if t == "Para" or t == "Plain" then
      local seen = {}
      for _, term in ipairs(terms) do
        if term.scope == "section" and state.section[term] then seen[term] = true end
      end
      block.content = index_inlines(block.content, terms, seen)
      for _, term in ipairs(terms) do
        if term.scope == "section" and seen[term] then state.section[term] = true end
      end
    elseif t == "BulletList" or t == "OrderedList" then
      for _, item in ipairs(block.content) do process(item, terms, state) end
    elseif t == "BlockQuote" then
      process(block.content, terms, state)
    elseif t == "Div" then
      local skip = false
      for _, c in ipairs(block.classes) do if SKIP_DIV[c] then skip = true end end
      if not skip then process(block.content, terms, state) end
    end
    -- Header, Table, Figure, CodeBlock, RawBlock, ... are left alone
  end
end

local function run(doc)
  local all_terms = load_terms()
  if #all_terms == 0 then return nil end
  local terms = {}
  local state = { section = {} }
  local skip_level = nil  -- level of the skipped section we are in (Exercises, ...)
  for _, block in ipairs(doc.blocks) do
    if block.t == "Header" then
      state.section = {}
      if block.level == 1 then
        -- Quarto renders the whole book as one document: a chapter starts at its level-1 heading `sec-ch-<stem>`
        terms = stem_of_header(block) and all_terms or {}
        skip_level = nil
      end
      if skip_level and block.level <= skip_level then skip_level = nil end
      if not skip_level and SKIP_HEADING[lower(pandoc.utils.stringify(block.content))] then
        skip_level = block.level
      end
    elseif not skip_level and #terms > 0 then
      process({ block }, terms, state)
    end
  end
  return doc
end

return { { Pandoc = run } }
