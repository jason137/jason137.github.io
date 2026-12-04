-- Give each standalone image a caption-free figure that links to the full-size
-- sheet in a new tab, and lazy-load it. (Pandoc only makes figures from captioned images.)
-- The link carries a Umami click event named after the file ("open vx_basis"), since the
-- full-size PNG opens outside the page and would otherwise go uncounted.
function Para(para)
  if #para.content ~= 1 or para.content[1].t ~= "Image" then return nil end
  local img = para.content[1]
  img.attributes.loading = "lazy"
  local stem = img.src:match("([^/]+)%.%w+$") or img.src
  local attrs = {target = "_blank", rel = "noopener", ["data-umami-event"] = "open " .. stem}
  local link = pandoc.Link({img}, img.src, "", attrs)
  return pandoc.Figure(pandoc.Plain({link}), {long = {}})
end
