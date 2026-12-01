<?php
add_action('wp_enqueue_scripts', function () {
    wp_enqueue_style('agency-fonts', 'https://fonts.googleapis.com/css2?family=Tajawal&display=swap', [], null);
    wp_enqueue_style('agency-main', get_template_directory_uri() . '/css/main.css', [], '2.3.0');
});
register_nav_menus(['primary' => 'Primary']);
