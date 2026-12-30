/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 테스터 도구: 부여할 수 있는 마법을 등급별로 모두 늘어놓은 창 (items/DevEnchanter)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.items.Bookmark;
import com.shatteredpixel.shatteredpixeldungeon.items.DevEnchanter;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.Dreaming;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.Reverie;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EtherClay;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.ScrollingListPane;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.Image;
import com.watabou.utils.ColorMath;
import com.watabou.utils.Reflection;

public class WndDevEnchant extends Window {

	//책갈피로 고를 때: 저주와 전용 마법은 빼고, 아래 단추는 '마법은 그대로 둔다'
	public static final boolean BOOKMARK = true;

	private final boolean bookmark;

	//고른 마법 (null이면 아래 단추)
	protected void picked( Object magic ){}

	private String text( String key ){ return bookmark ? Messages.get( Bookmark.class, key ) : Messages.get( DevEnchanter.class, key ); }

	public WndDevEnchant( Item item ){ this( item, false, false ); }

	//written: 이미 한 번 마법을 고른 책갈피 — 전용 마법 '기록'만
	public WndDevEnchant( final Item item, boolean bookmark, boolean written ){
		super();
		this.bookmark = bookmark;

		int w = (int) Math.min( PixelScene.landscape() ? 200 : 130, PixelScene.uiCamera.width - chrome.marginHor() );
		int h = Math.max( 120, Math.min( 220, (int) (PixelScene.uiCamera.height * 0.8f) ) );

		IconTitle title = new IconTitle( new ItemSprite( item ), Messages.titleCase( item.name() ) );
		title.setRect( 0, 0, w, 0 );
		add( title );
		resize( w, h );   //목록의 자리는 창의 자리를 보고 정해지므로 창부터

		ScrollingListPane list = new ScrollingListPane();
		add( list );
		float top = title.bottom() + 3;
		list.setRect( 0, top, w, h - top - 21 );

		if (item instanceof EtherClay && bookmark) list.addTitle( Messages.get( Bookmark.class, "clay" ) );   //에테르 점토의 전용 마법은 바꿀 수 없음
		else if (item instanceof EtherClay) group( list, item, "special", new Class<?>[]{ Reverie.class, Dreaming.class } );   //에테르 점토는 전용 마법 둘만
		else if (written) group( list, item, "special", new Class<?>[]{ item instanceof Weapon ? com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.Recording.class
				: com.shatteredpixel.shatteredpixeldungeon.items.armor.glyphs.Recording.class } );
		else if (item instanceof Weapon){
			group( list, item, "common", Weapon.Enchantment.common );
			group( list, item, "uncommon", Weapon.Enchantment.uncommon );
			group( list, item, "rare", Weapon.Enchantment.rare );
			if (!bookmark) group( list, item, "curses", Weapon.Enchantment.curses );
		} else {
			group( list, item, "common", Armor.Glyph.common );
			group( list, item, "uncommon", Armor.Glyph.uncommon );
			group( list, item, "rare", Armor.Glyph.rare );
			if (!bookmark) group( list, item, "curses", Armor.Glyph.curses );
		}

		RedButton erase = new RedButton( text( "erase" ) ){
			@Override
			protected void onClick() {
				hide();
				choose( item, null );
			}
		};
		erase.setRect( 0, h - 18, w, 18 );
		erase.enable( bookmark || (item instanceof Weapon ? ((Weapon) item).enchantment != null : ((Armor) item).glyph != null) );
		add( erase );

		list.scrollTo( 0, 0 );
	}

	private void choose( Item item, Object magic ){
		if (bookmark) picked( magic );
		else DevEnchanter.apply( item, magic );
	}

	private void group( ScrollingListPane list, final Item item, String key, Class<?>[] kinds ){
		list.addTitle( Messages.get( DevEnchanter.class, key ) );
		for (Class<?> c : kinds){
			final Object magic = Reflection.newInstance( c );
			if (magic == null) continue;
			final boolean wep = magic instanceof Weapon.Enchantment;
			final String name = Messages.titleCase( wep ? ((Weapon.Enchantment) magic).name() : ((Armor.Glyph) magic).name() );
			final ItemSprite.Glowing glow = wep ? ((Weapon.Enchantment) magic).glowing() : ((Armor.Glyph) magic).glowing();
			Image icon = new ItemSprite( item.image(), glow );
			if (icon.height() > 16) icon.scale.set( 16f / icon.height() );
			ScrollingListPane.ListItem row = new ScrollingListPane.ListItem( icon, null, name ){
				@Override
				public boolean onClick( float x, float y ) {
					if (!inside( x, y )) return false;
					final Window list = WndDevEnchant.this;
					String desc = wep ? ((Weapon.Enchantment) magic).desc() : ((Armor.Glyph) magic).desc();
					GameScene.show( new WndOptions( new ItemSprite( item.image(), glow ), name, desc,
							text( "apply" ), Messages.get( DevEnchanter.class, "back" ) ){
						@Override
						protected void onSelect( int index ) {
							if (index == 0){
								list.hide();
								choose( item, magic );
							}
						}
					} );
					return true;
				}
			};
			//이름을 마법의 빛깔로 (어두운 빛깔은 읽히게 밝힘)
			int c0 = glow == null ? 0xFFFFFF : glow.color;
			int sum = ((c0 >> 16) & 0xFF) + ((c0 >> 8) & 0xFF) + (c0 & 0xFF);
			row.hardlight( sum < 380 ? ColorMath.interpolate( c0, 0xFFFFFF, 0.5f ) : c0 );
			list.addItem( row );
		}
	}
}
