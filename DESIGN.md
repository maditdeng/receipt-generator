---
name: Precision Institutional
colors:
  surface: '#f7f9fb'
  surface-dim: '#d8dadc'
  surface-bright: '#f7f9fb'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#f2f4f6'
  surface-container: '#eceef0'
  surface-container-high: '#e6e8ea'
  surface-container-highest: '#e0e3e5'
  on-surface: '#191c1e'
  on-surface-variant: '#45464d'
  inverse-surface: '#2d3133'
  inverse-on-surface: '#eff1f3'
  outline: '#76777d'
  outline-variant: '#c6c6cd'
  surface-tint: '#565e74'
  primary: '#000000'
  on-primary: '#ffffff'
  primary-container: '#131b2e'
  on-primary-container: '#7c839b'
  inverse-primary: '#bec6e0'
  secondary: '#0058be'
  on-secondary: '#ffffff'
  secondary-container: '#2170e4'
  on-secondary-container: '#fefcff'
  tertiary: '#000000'
  on-tertiary: '#ffffff'
  tertiary-container: '#00201c'
  on-tertiary-container: '#009485'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#dae2fd'
  primary-fixed-dim: '#bec6e0'
  on-primary-fixed: '#131b2e'
  on-primary-fixed-variant: '#3f465c'
  secondary-fixed: '#d8e2ff'
  secondary-fixed-dim: '#adc6ff'
  on-secondary-fixed: '#001a42'
  on-secondary-fixed-variant: '#004395'
  tertiary-fixed: '#71f8e4'
  tertiary-fixed-dim: '#4fdbc8'
  on-tertiary-fixed: '#00201c'
  on-tertiary-fixed-variant: '#005048'
  background: '#f7f9fb'
  on-background: '#191c1e'
  surface-variant: '#e0e3e5'
typography:
  display-lg:
    fontFamily: Inter
    fontSize: 48px
    fontWeight: '700'
    lineHeight: 56px
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: Inter
    fontSize: 32px
    fontWeight: '600'
    lineHeight: 40px
    letterSpacing: -0.01em
  headline-lg-mobile:
    fontFamily: Inter
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
  title-md:
    fontFamily: Inter
    fontSize: 20px
    fontWeight: '600'
    lineHeight: 28px
  body-lg:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  body-md:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  label-md:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '600'
    lineHeight: 16px
    letterSpacing: 0.05em
  tabular-nums:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '500'
    lineHeight: 20px
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  unit: 4px
  container-padding: 24px
  gutter: 16px
  margin-sm: 12px
  margin-md: 24px
  margin-lg: 40px
---

## Brand & Style

The brand personality is authoritative, sophisticated, and technologically advanced. Targeted at institutional investors and financial analysts, the UI must evoke a sense of absolute reliability and real-time precision. 

The design style is **Corporate Modern** with a focus on **High-Density Minimalism**. It utilizes a dark, immersive frame to provide a high-contrast backdrop for white data containers, ensuring that financial metrics are the primary focal point. The aesthetic balances the weight of traditional finance with the agility of modern fintech through crisp lines, generous whitespace within components, and strategic use of vibrant accent colors for data visualization and calls to action.

## Colors

This design system employs a "Deep Frame" strategy. The application shell and layout backgrounds use the primary **Deep Slate (#0f172a)** to establish a professional, focused environment. Content resides on **White (#ffffff)** cards to ensure maximum legibility for complex data.

- **Primary:** Deep Slate is used for sidebar backgrounds, headers, and primary text contrast.
- **Secondary:** Electric Blue serves as the primary action color, signifying interactivity and progress.
- **Tertiary:** Teal is reserved for "success" states, positive market trends, and secondary data sets.
- **Neutral:** A range of cool grays (derived from #f8fafc) is used for borders, subtle backgrounds, and de-emphasized metadata.

## Typography

The typography system relies exclusively on **Inter** to maintain a systematic and utilitarian feel. To handle high data density, the system prioritizes "Tabular Figures" (tnum) for all numerical data to ensure columns of numbers align perfectly in tables and dashboards.

Headlines use tighter letter spacing and heavier weights to command attention, while body text remains neutral and highly legible. Labels use uppercase styling with slight letter spacing to differentiate metadata from actionable content. For mobile devices, headline sizes scale down strictly to prevent overflow in data-heavy views.

## Layout & Spacing

The design system uses a **Fluid Grid** model with a 12-column structure for desktop and a 4-column structure for mobile. A strict 4px base unit governs all dimensions to maintain mathematical harmony.

- **Desktop:** 24px outer margins with 16px gutters between cards. Content is organized in modular "widgets."
- **Tablet:** 20px margins with 12px gutters.
- **Mobile:** 16px margins. Complex data tables should utilize horizontal scrolling or card-stacking reflow.

Spacious internal padding (24px) is required within cards to offset the density of the data, providing "visual breathing room" that prevents the interface from feeling cluttered.

## Elevation & Depth

Visual hierarchy is achieved through a combination of **Tonal Layering** and **Crisp Micro-shadows**. 

Because the layout background is a dark slate, depth is created by "lifting" white containers. Every card uses a subtle, multi-layered shadow:
1. A very soft, wide ambient occlusion (8px blur, 2% opacity).
2. A sharp, narrow direct shadow (2px blur, 4% opacity) to define the edge.

Interactive elements like buttons use a slightly more pronounced shadow on hover to simulate physical lifting. Non-interactive regions use a 1px border (#e2e8f0) instead of shadows to maintain a clean, flat aesthetic for secondary information.

## Shapes

The shape language is defined by **Soft Geometric** forms. A standard radius of **12px (0.75rem)** is applied to all primary container cards and modals to soften the corporate aesthetic and make the interface feel modern.

- **Small elements:** Buttons, input fields, and tags use a 6px radius.
- **Containers:** Dashboard widgets and main content areas use 12px.
- **Selection states:** Active menu items use a 4px radius for a sharper, more precise appearance.

## Components

- **Buttons:** Primary buttons are solid Electric Blue with white text. Secondary buttons use a transparent background with a 1px Slate border. All buttons feature a 6px border radius.
- **Data Cards:** The core of the system. White background, 12px radius, and micro-shadows. Headers within cards should have a subtle bottom border (#f1f5f9).
- **Input Fields:** Use a 1px border (#cbd5e1). On focus, the border shifts to Electric Blue with a subtle 2px glow of the same color.
- **Status Chips:** Small, low-contrast pills. For example, "Active" uses a light teal background with dark teal text. No bold borders.
- **Data Tables:** Row-based layouts with subtle hover states (#f8fafc). No vertical borders; use horizontal lines only (#f1f5f9) to emphasize the flow of data.
- **Charts:** Utilize the secondary (Blue) and tertiary (Teal) colors for primary data series. Use a neutral mid-gray for grid lines and axes to keep them unobtrusive.