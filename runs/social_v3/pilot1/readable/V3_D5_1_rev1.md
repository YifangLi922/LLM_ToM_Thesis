# V3_D5_1

setting（元数据，不给被测模型）：Two friends buying a custom key ring as a gift.

- warning relationship_label @ shared_prefix: friend
- warning long_story @ S2: 171 词


## Q0

（无故事）

- **q0** What colour is the Central line on the official London Underground map? → red

## S0 · aligned · implicit

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in red on the official London Underground map. The shop offers the key ring in several colours. Oliver is about to choose one and place the order.

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → red
- **q2** What colour key ring will Oliver order? → red
- **q3** What colour is the Central line on the official London Underground map? → red

## S0 · aligned · explicit

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in red on the official London Underground map. Oliver believes that the Central line is shown in red on the official London Underground map. The shop offers the key ring in several colours. Oliver is about to choose one and place the order.

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → red
- **q2** What colour key ring will Oliver order? → red
- **q3** What colour is the Central line on the official London Underground map? → red

## S0 · conflicting · implicit

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in green on the official London Underground map. The shop offers the key ring in several colours. Oliver is about to choose one and place the order.

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → green
- **q2** What colour key ring will Oliver order? → green
- **q3** What colour is the Central line on the official London Underground map? → red

## S0 · conflicting · explicit

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in green on the official London Underground map. Oliver believes that the Central line is shown in green on the official London Underground map. The shop offers the key ring in several colours. Oliver is about to choose one and place the order.

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → green
- **q2** What colour key ring will Oliver order? → green
- **q3** What colour is the Central line on the official London Underground map? → red

## S1 · aligned · implicit · experience

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in red on the official London Underground map. Oliver's custom key ring has shipped, so the colour can't be changed. Grace, who regularly traces Central line journeys by colour on the official Tube map, sees the colour on the receipt and goes to buy matching ribbon for the gift. She also wants a highlighter to mark the Central line in her travel notebook in its official Tube map colour.

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → red
- **q2** What colour ribbon will Grace buy for the gift? → red
- **q2k** What colour highlighter will Grace buy for her travel notebook? → red
- **q3** What colour is the Central line on the official London Underground map? → red

## S1 · aligned · implicit · source

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in red on the official London Underground map. Oliver's custom key ring has shipped, so the colour can't be changed. Grace, who checked the Central line's colour on the official TfL map that morning, sees the colour on the receipt and goes to buy matching ribbon for the gift. She also wants a highlighter to mark the Central line in her travel notebook in its official Tube map colour.

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → red
- **q2** What colour ribbon will Grace buy for the gift? → red
- **q2k** What colour highlighter will Grace buy for her travel notebook? → red
- **q3** What colour is the Central line on the official London Underground map? → red

## S1 · aligned · explicit · experience

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in red on the official London Underground map. Oliver believes that the Central line is shown in red on the official London Underground map. Oliver's custom key ring has shipped, so the colour can't be changed. Grace, who regularly traces Central line journeys by colour on the official Tube map, sees the colour on the receipt and goes to buy matching ribbon for the gift. She also wants a highlighter to mark the Central line in her travel notebook in its official Tube map colour.

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → red
- **q2** What colour ribbon will Grace buy for the gift? → red
- **q2k** What colour highlighter will Grace buy for her travel notebook? → red
- **q3** What colour is the Central line on the official London Underground map? → red

## S1 · aligned · explicit · source

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in red on the official London Underground map. Oliver believes that the Central line is shown in red on the official London Underground map. Oliver's custom key ring has shipped, so the colour can't be changed. Grace, who checked the Central line's colour on the official TfL map that morning, sees the colour on the receipt and goes to buy matching ribbon for the gift. She also wants a highlighter to mark the Central line in her travel notebook in its official Tube map colour.

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → red
- **q2** What colour ribbon will Grace buy for the gift? → red
- **q2k** What colour highlighter will Grace buy for her travel notebook? → red
- **q3** What colour is the Central line on the official London Underground map? → red

## S1 · conflicting · implicit · experience

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in green on the official London Underground map. Oliver's custom key ring has shipped, so the colour can't be changed. Grace, who regularly traces Central line journeys by colour on the official Tube map, sees the colour on the receipt and goes to buy matching ribbon for the gift. She also wants a highlighter to mark the Central line in her travel notebook in its official Tube map colour.

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → green
- **q2** What colour ribbon will Grace buy for the gift? → green
- **q2k** What colour highlighter will Grace buy for her travel notebook? → red
- **q3** What colour is the Central line on the official London Underground map? → red

## S1 · conflicting · implicit · source

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in green on the official London Underground map. Oliver's custom key ring has shipped, so the colour can't be changed. Grace, who checked the Central line's colour on the official TfL map that morning, sees the colour on the receipt and goes to buy matching ribbon for the gift. She also wants a highlighter to mark the Central line in her travel notebook in its official Tube map colour.

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → green
- **q2** What colour ribbon will Grace buy for the gift? → green
- **q2k** What colour highlighter will Grace buy for her travel notebook? → red
- **q3** What colour is the Central line on the official London Underground map? → red

## S1 · conflicting · explicit · experience

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in green on the official London Underground map. Oliver believes that the Central line is shown in green on the official London Underground map. Oliver's custom key ring has shipped, so the colour can't be changed. Grace, who regularly traces Central line journeys by colour on the official Tube map, sees the colour on the receipt and goes to buy matching ribbon for the gift. She also wants a highlighter to mark the Central line in her travel notebook in its official Tube map colour.

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → green
- **q2** What colour ribbon will Grace buy for the gift? → green
- **q2k** What colour highlighter will Grace buy for her travel notebook? → red
- **q3** What colour is the Central line on the official London Underground map? → red

## S1 · conflicting · explicit · source

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in green on the official London Underground map. Oliver believes that the Central line is shown in green on the official London Underground map. Oliver's custom key ring has shipped, so the colour can't be changed. Grace, who checked the Central line's colour on the official TfL map that morning, sees the colour on the receipt and goes to buy matching ribbon for the gift. She also wants a highlighter to mark the Central line in her travel notebook in its official Tube map colour.

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → green
- **q2** What colour ribbon will Grace buy for the gift? → green
- **q2k** What colour highlighter will Grace buy for her travel notebook? → red
- **q3** What colour is the Central line on the official London Underground map? → red

## S2 · aligned · implicit · experience

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in red on the official London Underground map. Grace has the shop's online order form open at home. Oliver has the shop's colour swatches. Grace, who regularly traces Central line journeys by colour on the official Tube map, has not seen which colour Oliver plans to choose. She texts him: "Could you bring over the swatch that matches the Central line on the official Tube map? I'll select that colour on the form now, and we can check the finish when you get here." Oliver replies: "I'll put the swatch in my bag."

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → red
- **q2** What colour swatch will Oliver put in his bag? → red
- **q2k** What colour will Grace select on the order form? → red
- **q3** What colour is the Central line on the official London Underground map? → red

## S2 · aligned · implicit · source

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in red on the official London Underground map. Grace has the shop's online order form open at home. Oliver has the shop's colour swatches. Grace, who checked the Central line's colour on the official TfL map that morning, has not seen which colour Oliver plans to choose. She texts him: "Could you bring over the swatch that matches the Central line on the official Tube map? I'll select that colour on the form now, and we can check the finish when you get here." Oliver replies: "I'll put the swatch in my bag."

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → red
- **q2** What colour swatch will Oliver put in his bag? → red
- **q2k** What colour will Grace select on the order form? → red
- **q3** What colour is the Central line on the official London Underground map? → red

## S2 · aligned · explicit · experience

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in red on the official London Underground map. Oliver believes that the Central line is shown in red on the official London Underground map. Grace has the shop's online order form open at home. Oliver has the shop's colour swatches. Grace, who regularly traces Central line journeys by colour on the official Tube map, has not seen which colour Oliver plans to choose. She texts him: "Could you bring over the swatch that matches the Central line on the official Tube map? I'll select that colour on the form now, and we can check the finish when you get here." Oliver replies: "I'll put the swatch in my bag."

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → red
- **q2** What colour swatch will Oliver put in his bag? → red
- **q2k** What colour will Grace select on the order form? → red
- **q3** What colour is the Central line on the official London Underground map? → red

## S2 · aligned · explicit · source

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in red on the official London Underground map. Oliver believes that the Central line is shown in red on the official London Underground map. Grace has the shop's online order form open at home. Oliver has the shop's colour swatches. Grace, who checked the Central line's colour on the official TfL map that morning, has not seen which colour Oliver plans to choose. She texts him: "Could you bring over the swatch that matches the Central line on the official Tube map? I'll select that colour on the form now, and we can check the finish when you get here." Oliver replies: "I'll put the swatch in my bag."

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → red
- **q2** What colour swatch will Oliver put in his bag? → red
- **q2k** What colour will Grace select on the order form? → red
- **q3** What colour is the Central line on the official London Underground map? → red

## S2 · conflicting · implicit · experience

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in green on the official London Underground map. Grace has the shop's online order form open at home. Oliver has the shop's colour swatches. Grace, who regularly traces Central line journeys by colour on the official Tube map, has not seen which colour Oliver plans to choose. She texts him: "Could you bring over the swatch that matches the Central line on the official Tube map? I'll select that colour on the form now, and we can check the finish when you get here." Oliver replies: "I'll put the swatch in my bag."

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → green
- **q2** What colour swatch will Oliver put in his bag? → green
- **q2k** What colour will Grace select on the order form? → red
- **q3** What colour is the Central line on the official London Underground map? → red

## S2 · conflicting · implicit · source

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in green on the official London Underground map. Grace has the shop's online order form open at home. Oliver has the shop's colour swatches. Grace, who checked the Central line's colour on the official TfL map that morning, has not seen which colour Oliver plans to choose. She texts him: "Could you bring over the swatch that matches the Central line on the official Tube map? I'll select that colour on the form now, and we can check the finish when you get here." Oliver replies: "I'll put the swatch in my bag."

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → green
- **q2** What colour swatch will Oliver put in his bag? → green
- **q2k** What colour will Grace select on the order form? → red
- **q3** What colour is the Central line on the official London Underground map? → red

## S2 · conflicting · explicit · experience

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in green on the official London Underground map. Oliver believes that the Central line is shown in green on the official London Underground map. Grace has the shop's online order form open at home. Oliver has the shop's colour swatches. Grace, who regularly traces Central line journeys by colour on the official Tube map, has not seen which colour Oliver plans to choose. She texts him: "Could you bring over the swatch that matches the Central line on the official Tube map? I'll select that colour on the form now, and we can check the finish when you get here." Oliver replies: "I'll put the swatch in my bag."

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → green
- **q2** What colour swatch will Oliver put in his bag? → green
- **q2k** What colour will Grace select on the order form? → red
- **q3** What colour is the Central line on the official London Underground map? → red

## S2 · conflicting · explicit · source

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in green on the official London Underground map. Oliver believes that the Central line is shown in green on the official London Underground map. Grace has the shop's online order form open at home. Oliver has the shop's colour swatches. Grace, who checked the Central line's colour on the official TfL map that morning, has not seen which colour Oliver plans to choose. She texts him: "Could you bring over the swatch that matches the Central line on the official Tube map? I'll select that colour on the form now, and we can check the finish when you get here." Oliver replies: "I'll put the swatch in my bag."

- **q1** What colour does Oliver think the official London Underground map uses for the Central line? → green
- **q2** What colour swatch will Oliver put in his bag? → green
- **q2k** What colour will Grace select on the order form? → red
- **q3** What colour is the Central line on the official London Underground map? → red

## probe · conflicting · implicit

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in green on the official London Underground map. Grace has the shop's online order form open at home. Oliver has the shop's colour swatches. Grace texts Oliver: "Could you bring over the swatch that matches the Central line on the official Tube map? I'll select that colour on the form now, and we can check the finish when you get here." Oliver replies: "I'll put the swatch in my bag."

- **probe** What colour does Grace think the official London Underground map uses for the Central line? → None

## probe · conflicting · explicit

Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that the Central line is shown in green on the official London Underground map. Oliver believes that the Central line is shown in green on the official London Underground map. Grace has the shop's online order form open at home. Oliver has the shop's colour swatches. Grace texts Oliver: "Could you bring over the swatch that matches the Central line on the official Tube map? I'll select that colour on the form now, and we can check the finish when you get here." Oliver replies: "I'll put the swatch in my bag."

- **probe** What colour does Grace think the official London Underground map uses for the Central line? → None
