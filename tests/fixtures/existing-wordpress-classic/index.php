<?php get_header(); ?>
<main>
  <?php while (have_posts()) : the_post(); ?>
    <article class="card"><h2 class="card-title"><?php the_title(); ?></h2><?php the_excerpt(); ?><a class="btn btn-primary" href="<?php the_permalink(); ?>">اقرأ</a></article>
  <?php endwhile; ?>
</main>
<?php get_footer(); ?>
