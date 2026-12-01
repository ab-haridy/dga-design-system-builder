<!doctype html>
<html <?php language_attributes(); ?>>
<head>
  <meta charset="<?php bloginfo('charset'); ?>">
  <?php wp_head(); ?>
</head>
<body <?php body_class(); ?>>
<nav class="navbar"><?php wp_nav_menu(['theme_location' => 'primary', 'container' => false]); ?></nav>
