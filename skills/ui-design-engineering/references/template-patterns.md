# Template patterns by user task

Use the index to open the relevant sections. These observations were collected on 2026-11-21 in Chromium at 1440 × 900 and 390 × 844 CSS pixels. The studies cover public sample content and reversible actions. Device, interaction, and motion gaps are called out where they affect a conclusion.

| User task | Start with |
| --- | --- |
| Understand the offer or trust the provider | Identity, navigation, and visual rhythm |
| Find and complete a transaction | Booking, shopping, and events |
| Scan information or do recurring work | Search, dashboards, and workspaces |
| Learn, evaluate, or contribute | Pricing, documentation, learning, and donations |

## Use the reference during planning

Read the existing interface, audience, and constraints. Retrieve the two patterns closest to the main task and use their tradeoffs to identify what still needs a decision. Ask questions with a consequence the user can picture, such as which action must appear before the first swipe or which status a phone user should see at a glance. Carry the answer into the brief as a layout or interaction requirement and name the browser check that will verify it. Skip questions the brief already answers.

When the brief needs new evidence and allows public browsing, follow a listing through Live Preview to the rendered demo. Inspect the entry screen, one interior screen, and the key action at desktop and phone sizes. Compare first paint, scroll, and the action state for motion. Exercise keyboard, touch, and reduced-motion behavior where it matters. Name unavailable or untested states. Save a pattern only when it adds a distinct design choice. Record the source with the new observation, project fit, original adaptation, and check. Use each project's own assets, content, and components. [ThemeForest Site Templates](https://themeforest.net/category/site-templates)

## Identity, navigation, and visual rhythm

### Establish an identity and give readers context

Sundial Personal Portfolio places a small portrait inside a display headline. A three-column context strip ends up as stacked rows on a phone. The detail view puts the breadcrumb and summary before four project facts. Enter opened the menu and Escape closed it with focus on the trigger. Initial phone content was visible with reduced motion, though animations ran after the work link was tapped. Use an editorial introduction with an optional portrait and a separate primary action. Check that long translations wrap without splitting the heading or pushing the action below the first screen. Ask whether the opening should introduce the person, the service, or the outcome. [Sundial home](https://sundial.pdthemes.de/portfolio/index.html) · [Project detail](https://sundial.pdthemes.de/portfolio/project-tidewell-banking.html)

### Pace an introduction and let examples follow

Redox splits the headline and support copy on a wide screen. Its staggered four-column portfolio becomes a single column on a phone. A line still changed opacity on scroll with reduced motion enabled. Use a short reveal where the reading sequence benefits and show its final state immediately with reduced motion. Keep action order readable and links operable through the layout change. Ask which content needs to be visible before any reveal and where a brief pause would help comprehension. [Redox home](https://html.ravextheme.com/redox/light/creative-agency.html) · [Portfolio detail](https://html.ravextheme.com/redox/light/portfolio-details.html)

### Let motion demonstrate something specific

FlyStudio pairs condensed display type with a muted loop. The narrow layout stacks headline, media, and supporting copy. The theme switch responded to Enter and emulated touch. The video continued after reduced motion was enabled during the session. The phone observation used a resized live page after a fresh touch-context load timed out. Use an original static poster with the same meaning and an optional short clip with a pause control. Check initial reduced motion and a preference change while the page is open. Ask what the moving image needs to demonstrate and how the poster can convey it. [FlyStudio home](https://mixdesign.dev/themeforest/flst/index-studio-multipage.html) · [Project detail](https://mixdesign.dev/themeforest/flst/project-details.html)

### Keep the next action recognizable across pages

Crafto Corporate uses a consistent consultation action, a large image-led hero, and a Services detail headed by a title and proof points. The hero arrow and mobile dot advanced the slides. The arrow lacked an accessible name and could not take keyboard focus. Autoplay continued with reduced motion enabled. Use a stable image and route-level action for service navigation. When rotating content has a clear job, use named buttons and pause behavior. Check that the same action is reachable in every slide and at both widths. Ask which action belongs on every public page. [Crafto home](https://craftohtml.themezaa.com/demo-corporate.html) · [Services](https://craftohtml.themezaa.com/demo-corporate-services.html)

## Booking, shopping, and events

### Make it easy to start an appointment

Hospil Child Care keeps Book Appointment in the first screen at both widths and offers a separate provider-discovery action. Its appointment form sits beside reassurance on desktop. On a phone the reassurance appears above the form, with the first field near 969 px. The department picker accepted Enter and touch selection. Escape dismissed the date picker. Keep the first actionable field near the form heading and move longer reassurance below it on a phone if it delays the task. Check the first field and return focus when a picker closes. Ask whether callers already know whom they want to see or need provider guidance first. [Hospil Child Care home](https://hospil-next.vercel.app/home-v3) · [Appointment](https://hospil-next.vercel.app/appointment)

### Make date and availability choices easy to revise

Togo keeps destination search near the top and stacks destination, date, and guests on a phone. Its date picker narrows from about 700 px to 300 px and can overlay the next field. The study did not verify a completed date range. The detail page's booking action landed below the first screen at both widths. Keep a visible booking entry and show the date range on return to the form. Check that the picker can be opened, adjusted, and dismissed by keyboard and touch without blocking the next control. Ask whether users need to see availability before they commit to a date. [Togo home](https://togo-html.vercel.app/) · [Tour results](https://togo-html.vercel.app/tour-grid.html) · [Tour detail](https://togo-html.vercel.app/tour-details-2.html)

### Carry product choices into checkout

Amerce opens a size-chart modal and a cart drawer at both widths. The phone layout has a compact bottom rail for shopping, search, wishlist, and cart. The desktop drawer needed its close control in the tested sequence. Checkout put account fields before contact details on a phone. Carry the selection, quantity, and total from product to cart and order review. Provide a labelled guest path where supported. Check drawer focus return and verify that a fixed rail leaves the cart action visible. Ask whether sign-in is required and which selections users must confirm before payment. [Amerce product](https://tfamerce.vercel.app/product-detail.html) · [Checkout](https://tfamerce.vercel.app/checkout.html)

### Connect a programme to a specific ticket choice

Eventrox switches agenda panels when visitors select a dated card. The same dated cards take more vertical room on a phone, and the day controls in the demo did not take keyboard focus. Its three ticket-tier links led to the same URL. Use compact day navigation and carry the tier and price into the next screen. Check keyboard activation, visible selection, and the price after navigation. Ask whether the event date or the ticket tier drives the decision. [Eventrox home](https://expert-themes.com/html/eventrox/) · [Schedule](https://expert-themes.com/html/eventrox/schedule.html) · [Ticket form](https://expert-themes.com/html/eventrox/buy-ticket.html)


## Search, dashboards, and workspaces

### Bring triage controls forward on narrow screens

Vuexy's analytics summaries stack on a phone. On its User List, the summary stack pushed filtering from y279 on desktop to y757 on a phone. The Active filter changed the sample count from 50 to 17 at both widths. The narrow table keeps the user and a disclosure control. Put task-critical filters before expendable summaries and keep enough identity and status to decide which row to open. Check the count, selected filters, named row disclosure, and state after returning from detail. Ask which columns and controls users need for the first decision. [Vuexy Analytics](https://demos.pixinvent.com/vuexy-html-admin-template/html/vertical-menu-template/dashboard-analytics.html) · [User List](https://demos.pixinvent.com/vuexy-html-admin-template/html/vertical-menu-template/app-user-list.html)

### Move from queue to conversation with context

Faivra presents the queue, conversation, and contact details in three desktop panes. On a phone it starts with the queue and exposes contact details on demand. Selecting an inbox item changed the heading and left Send disabled in an empty composer. The detail showed the handoff reason and draft attribution. Use a list-to-detail transition on narrow screens and a clear return path to the same queue position. Distinguish draft, operator action, and handoff with visible states. Test that switching items updates the composer and context, and that returning restores focus and filters. Ask which events require human review and which context the reviewer needs. [Faivra dashboard](https://demo.modeltheme.com/html/faivra/) · [Inbox](https://demo.modeltheme.com/html/faivra/inbox.html)

### Let people change how they browse without losing their place

City Listing places location, category, and result count together. Its map control enlarged the map at both widths. The desktop results overflowed the viewport in the sample and the map control exposed text without a button role. Use a named list/map switch and preserve filters and selected results across the change. Keep list results available while the map loads or fails. Check keyboard activation, stable selection, and no horizontal overflow outside the map. Ask whether location or result attributes drive the search. [City Listing home](https://wt.ax/city-listing/) · [Results](https://wt.ax/city-listing/listings-option-1.html) · [Listing detail](https://wt.ax/city-listing/listing-detail.html)

### Keep recurring destinations close on a phone

Mobilekit shows a fixed five-icon bottom bar and puts extra destinations behind More. Enter and touch reached the Pages view. Escape closed More after focus entered the drawer. Several icon links lacked accessible names. Choose a short fixed set of frequent destinations and give each a name and current state. Check focus return, keyboard reachability, viewport safe areas, and the last content row when the bottom bar is visible. Ask which destinations users switch between often enough to stay in the bar. [Mobilekit home](https://mobilekit.bragherstudio.com/view29/index.html) · [Pages](https://mobilekit.bragherstudio.com/view29/app-pages.html)


## Pricing, documentation, learning, and donations

### Explain how pricing changes with the billing period

Sasico places three aligned pricing cards on desktop and stacks them on a phone. The period control changed its selected state after Enter and touch. All three displayed amounts remained $30, $49, and $98, and the unit stayed per month. Derive the card amounts and units from the selected billing period. Show the charged total where it affects the user's choice. Check the displayed amount, unit, and selection after both keyboard and touch activation. Ask whether users compare monthly equivalents, the actual charge, or both. [Sasico home](https://sasico.ibthemespro.com/saas-light/) · [Pricing](https://sasico.ibthemespro.com/saas-light/pricing-table.html)

### Keep the query and next step visible in documentation

Docy puts search, a content scope, and suggested topics together. Enter submitted a query in both viewports. The unrecognized query reloaded the same content inventory and showed no empty-results message in the demo. Keep a labelled input with the current query and scope visible after search. Give an empty state a way to broaden scope or browse a real topic. Check that the keyboard can reach the first result and that changing scope retains the query. Ask whether users usually know a term or are browsing for a task. [Docy home](https://html-template.spiderthemes.net/docy/) · [Documentation](https://html-template.spiderthemes.net/docy/doc-main.html)

### Show a consistent set of course facts

EduBlink exposes course category, rating, price, and lesson count from the catalog. The detail page keeps overview, curriculum, instructor, and reviews available as tabs. The tabs changed to a 2 × 2 layout on the phone and Curriculum opened by Enter and touch. The selected card led to a detail heading for a different course. Give each course the same decision facts and keep prerequisites and curriculum close to enrollment. Check that the detail heading matches the selected course, the tab content follows its control in reading order, and enrollment stays easy to find. Ask which course fact most often determines enrollment. [EduBlink programming catalog](https://edublink-html.devsblink.com/index-programming.html) · [Course detail](https://edublink-html.devsblink.com/course-details.html)

### Make contribution amounts and campaign progress trustworthy

Giveon groups suggested amounts with campaign progress and includes project details below. The demo printed 85% alongside $30,355 raised toward $45,000, and the custom amount control used an email input. A $250 suggestion selected at both widths after the loader cleared, while the custom field stayed blank. The project accordion expanded on a phone. Generate the progress indicator and totals from the same facts. Accept an editable amount with an explicit currency and show validation and the final total before confirmation. Check that selecting a suggestion and editing it keep the value in sync, and that progress agrees with the totals. Ask what evidence a visitor needs before choosing an amount. [Giveon home](https://html.awaikenthemes.com/giveon/) · [Program detail](https://html.awaikenthemes.com/giveon/program-single.html)
