# Wove Website Documentation (www.go-go-gaia.com)

## Overview
This is the marketing website for Wove (formerly Go Go Gaia, then Veya), an all-in-one women's health tracking app developed by Wove Inc. (formerly Holland Neurotech Inc.). The website is hosted on GitHub Pages at www.go-go-gaia.com.

## Project Structure
```
gaia-health.github.io/
├── index.html              # Main landing page
├── styles.css              # Custom styling
├── script.js              # JavaScript functionality
├── CNAME                  # Custom domain configuration
├── robots.txt             # Search engine directives
├── sitemap.xml           # Site structure for SEO
├── Logo1.png             # Company logo
├── blog/                 # Blog content
│   ├── index.html        # Blog landing page
│   ├── cycle-syncing-guide.html
│   ├── habit-tracking-success.html
│   ├── mood-tracking-benefits.html
│   └── pregnancy-wellness-tips.html
└── images/               # App screenshots and assets
    └── [various app screenshots]
```

## Key Features
- **Responsive Design**: Built with Bootstrap 5.3.2 for mobile-first responsiveness
- **Interactive Elements**: 
  - Image carousel showcasing app screenshots
  - Dynamic text animation ("Understand your health/cycle/body/mood")
  - Testimonial carousel
  - FAQ accordion
- **SEO Optimized**: 
  - Comprehensive meta tags and Open Graph data
  - Structured data (Schema.org) for app discovery
  - Sitemap for search engines
- **Analytics**: Google Analytics integration (G-ZEM6KB1QWF)
- **Blog Section**: Educational content about women's health topics

## Technologies Used
- HTML5
- CSS3 with custom animations (Animate.css)
- JavaScript (vanilla)
- Bootstrap 5.3.2
- Bootstrap Icons
- Google Fonts (Quicksand — the only loaded web font; Georgia for serif accents. Verified against styles.css 2026-07-15; an earlier version of this doc wrongly said Montserrat/Open Sans)

## App Information
- **App Name**: Wove (never write Veya or Go Go Gaia as the current name; `scripts/rename-veya-to-wove.py` fixes pages that do)
- **Platform**: iOS (App Store)
- **Company**: Wove Inc. (formerly Holland Neurotech Inc.)
- **Contact**: abby@wovewomen.com
- **Social Media**: 
  - Twitter: @holland_neuro
  - Instagram: @gogogaia_tracker
  - TikTok: @gogogaia_tracker

## Key Marketing Points
1. **1-Click Logging**: Simple tracking of health metrics
2. **Cycle Tracking**: Accurate predictions and insights
3. **Pregnancy Mode**: Specialized tracking for pregnancy
4. **Habit Tracking**: Auto-updating custom habits
5. **Correlation Insights**: Understanding health patterns
6. **All-in-One Dashboard**: Comprehensive health view

## Development Notes
- The site uses a sticky navigation bar with smooth scrolling
- Animations are triggered on scroll using Animate.css
- The dynamic word animation cycles through different health aspects
- All external links open in new tabs for better user experience
- The site includes both free and premium app features messaging

## Web app link
Every link or mention of the web app is `<a href="https://app.myveya.com/..." data-app-link>` (mentions add `data-app-link-text`). `js/app-link.js` holds `WOVE_APP_ORIGIN` and rewrites the origin at load; to move the app, change that one line. New app links must carry `data-app-link` and the page must include `/js/app-link.js` before `analytics-events.js`.

## Deployment
- Hosted on GitHub Pages
- Custom domain: www.go-go-gaia.com
- SSL enabled through GitHub Pages

## Future Considerations
- Consider adding a package.json for dependency management
- Could implement a build process for CSS/JS optimization
- Blog posts could benefit from a consistent template system
- Consider adding more interactive features or calculators related to women's health