<?php
/**
 * Theme setup for the Platforms Code (DGA) design system.
 * Written by the DGA design system builder skill. See DESIGN_SYSTEM.md.
 */

if (!defined('ABSPATH')) {
    exit;
}

define('DGA_THEME_VERSION', '1.1.0');

/** Front end: the design system first, then the WordPress bridge, then the theme's own style.css. */
add_action('wp_enqueue_scripts', function () {
    $uri = get_theme_file_uri('assets/dga/css/dga.css');
    wp_enqueue_style('dga', $uri, [], DGA_THEME_VERSION);
    wp_enqueue_style('dga-wordpress', get_theme_file_uri('assets/dga-wordpress.css'), ['dga'], DGA_THEME_VERSION);
    wp_enqueue_style('dga-theme', get_stylesheet_uri(), ['dga-wordpress'], DGA_THEME_VERSION);
    // Mobile menu for the header. Without it the menu links stay visible, stacked.
    wp_enqueue_script('dga-header', get_theme_file_uri('assets/dga/js/dga-header.js'), [], DGA_THEME_VERSION,
        ['in_footer' => true, 'strategy' => 'defer']);
});

/** The header menu needs a fixed id: the toggle button points at it with aria-controls. */
add_filter('render_block_core/navigation', function ($html, $block) {
    if (!str_contains($block['attrs']['className'] ?? '', 'dga-header__nav')) {
        return $html;
    }
    $tags = new WP_HTML_Tag_Processor($html);
    if ($tags->next_tag('nav')) {
        $tags->set_attribute('id', 'dga-main-nav');
        $tags->set_attribute('aria-label', 'القائمة الرئيسية');
    }
    return $tags->get_updated_html();
}, 10, 2);

/** Editor: the same CSS inside the editor canvas, so blocks look the same while editing. */
add_action('after_setup_theme', function () {
    add_theme_support('editor-styles');
    add_editor_style(['assets/dga/css/dga.css', 'assets/dga-wordpress.css']);
    remove_theme_support('core-block-patterns');
});

/** Editor canvas: button classes, see assets/dga-editor.js. enqueue_block_assets reaches the editor iframe. */
add_action('enqueue_block_assets', function () {
    if (is_admin()) {
        wp_enqueue_script('dga-editor', get_theme_file_uri('assets/dga-editor.js'), [], DGA_THEME_VERSION, true);
    }
});

/** Button block styles. Each maps to a dga-btn variant in the render filter below. */
add_action('init', function () {
    $styles = [
        'dga-primary'          => 'أساسي',
        'dga-secondary-solid'  => 'ثانوي',
        'dga-secondary-outline' => 'ثانوي بحد',
        'dga-neutral'          => 'محايد',
        'dga-subtle'           => 'خفيف',
        'dga-transparent'      => 'شفاف',
        'dga-destructive'      => 'حذف',
    ];
    foreach ($styles as $name => $label) {
        register_block_style('core/button', ['name' => $name, 'label' => $label, 'is_default' => $name === 'dga-primary']);
    }
    register_block_pattern_category('dga', ['label' => 'كود المنصات']);
});

/**
 * Put the dga-btn classes on the button element itself (the block's className lands on the wrapper).
 * Core's own "outline" style becomes the secondary outline variant.
 */
add_filter('render_block_core/button', function ($html, $block) {
    $class = $block['attrs']['className'] ?? '';
    $variant = 'primary';
    if (preg_match('/is-style-dga-([a-z-]+)/', $class, $m)) {
        $variant = $m[1];
    } elseif (str_contains($class, 'is-style-outline')) {
        $variant = 'secondary-outline';
    }
    $tags = new WP_HTML_Tag_Processor($html);
    while ($tags->next_tag()) {
        if ($tags->has_class('wp-block-button__link')) {
            $tags->add_class('dga-btn');
            if ($variant !== 'primary') {
                $tags->add_class('dga-btn--' . $variant);
            }
            break;
        }
    }
    return $tags->get_updated_html();
}, 10, 2);

/** Navigation links in the header get the dga-header__item look. */
add_filter('render_block_core/navigation-link', function ($html) {
    $tags = new WP_HTML_Tag_Processor($html);
    if ($tags->next_tag(['class_name' => 'wp-block-navigation-item__content'])) {
        $tags->add_class('dga-header__item');
    }
    return $tags->get_updated_html();
});
