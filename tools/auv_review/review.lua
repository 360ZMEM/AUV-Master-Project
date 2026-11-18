-- Hidden Markdown comments become page breaks only in the PDF/LaTeX view.
function RawBlock(el)
  if FORMAT:match('latex') and el.format == 'html' then
    if el.text:match('review%-page') then return pandoc.RawBlock('latex', '\\clearpage') end
    local id = el.text:match('<a id="([%w%-]+)"></a>')
    if id then return pandoc.RawBlock('latex', '\\hypertarget{' .. id .. '}{}') end
  end
end

-- Explicit widths keep small preview tables inside the page as well.
function Table(el)
  if FORMAT:match('latex') and el.widths and #el.widths > 0 then
    for i = 1, #el.widths do el.widths[i] = 1 / #el.widths end
  end
  return el
end
