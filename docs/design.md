# Operion / design system — revision 03

The interface is an operational field journal, inspired by technical publications and measurement instruments. It uses a warm uncoated paper surface (#f0ebdf), graphite ink (#22231e) and a single vermilion signal colour (#ac321d). Georgia is used for editorial headings and Courier New for numbered folios and instrument labels; native sans-serif is used for working text.

Navigation is a horizontal, numbered document index. The overview is an asymmetric spread: inventory valuation and daily sales on the left, shortage bars and an operating register on the right. The login is a two-part technical cover sheet with an original inline SVG schematic. The other six sections use ruled registers, forms and tables rather than card grids. No gradients, shadows, rounded dashboard cards or external font assets.

Responsive rules stack the spread on smaller screens, let the index scroll horizontally, preserve visible keyboard focus and keep tables locally scrollable. Red is used for shortages, warning text and the last sales bar, with explicit text labels. All existing API routes and public demo data contracts remain unchanged. The public demo remains a browser simulation, not a production backend.
