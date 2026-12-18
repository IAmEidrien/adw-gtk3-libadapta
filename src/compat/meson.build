python = import('python').find_installation()
palette_source = files('../theme-light/gtk4/libadwaita.css', '../sass/gtk4/libadwaita-tweaks.scss')
palettes = []
foreach mode : ['light', 'dark']
  palettes += [configure_file(
    input: palette_source,
    output: 'palette-' + mode + '.css',
    command: [python, files('palette.py'), mode, '@INPUT0@', '@INPUT1@', '@OUTPUT@'],
  )]
endforeach

foreach theme : [theme_dir, theme_dir_dark]
  install_data(palettes, 'widgets.css', install_dir: theme / 'adw-compat-1.5')
endforeach

foreach library, resource : {'libadwaita': 'Adwaita', 'libadapta': 'Adapta'}
  foreach entry, override : {
    'base.css': 'widgets.css',
    'defaults-light.css': 'palette-light.css',
    'defaults-dark.css': 'palette-dark.css',
  }
    wrapper = configure_file(
      input: 'import.css.in',
      output: library + '-' + entry,
      configuration: {
        'Resource': resource,
        'Entry': entry,
        'Override': override,
      },
    )
    foreach theme : [theme_dir, theme_dir_dark]
      install_data(wrapper, install_dir: theme / (library + '-1.5'), rename: entry)
    endforeach
  endforeach
endforeach
