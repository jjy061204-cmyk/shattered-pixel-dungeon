/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점 (플래티넘 칩으로만 삼)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.platinum.*;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.ScrollingListPane;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Reflection;

//물건 목록: 영약 4 · 아르카나 카드 · 부착물 7 · 미니 앙크 · 부적 5. 누르면 설명과 [사기]
public class WndPlatinumShop extends Window {

	private static final int WIDTH = 134;

	public static class Entry {
		public final Class<? extends Item> cls;
		public final int price;
		public final String group;
		Entry( String group, Class<? extends Item> cls, int price ){ this.group = group; this.cls = cls; this.price = price; }
	}

	public static final Entry[] CATALOG = {
			new Entry( "tonic", ReversalTonic.class, 18 ),
			new Entry( "tonic", FortuneTonic.class, 15 ),
			new Entry( "tonic", LastStandTonic.class, 30 ),
			new Entry( "tonic", FocusTonic.class, 20 ),
			new Entry( "card", ArcanaCard.class, 22 ),
			new Entry( "charm", WhetstoneCharm.class, 45 ),
			new Entry( "charm", FeatherCharm.class, 40 ),
			new Entry( "charm", RibbonCharm.class, 45 ),
			new Entry( "charm", ChipCharm.class, 35 ),
			new Entry( "charm", BellCharm.class, 40 ),
			new Entry( "charm", KnotCharm.class, 40 ),
			new Entry( "charm", FangCharm.class, 40 ),
			new Entry( "ankh", MiniAnkh.class, 120 ),
			new Entry( "talisman", FireTalisman.class, 12 ),
			new Entry( "talisman", PoisonTalisman.class, 12 ),
			new Entry( "talisman", ParalysisTalisman.class, 15 ),
			new Entry( "talisman", FrostTalisman.class, 12 ),
			new Entry( "talisman", ShockTalisman.class, 12 ),
	};

	private RenderedTextBlock chips;

	public WndPlatinumShop(){
		super();
		int height = (int) Math.min( 220, PixelScene.uiCamera.height * 0.85f );

		Image chip = new ItemSprite( ItemSpriteSheet.PLATINUM_CHIP );
		chip.x = 0; chip.y = 0;
		add( chip );
		RenderedTextBlock title = PixelScene.renderTextBlock( Messages.get( this, "title" ), 9 );
		title.hardlight( TITLE_COLOR );
		title.setPos( 18, (16 - title.height()) / 2f );
		add( title );
		chips = PixelScene.renderTextBlock( "", 6 );
		add( chips );
		chips.setPos( 0, 18 );
		refresh();

		ScrollingListPane list = new ScrollingListPane();
		add( list );
		String group = null;
		for (final Entry e : CATALOG){
			if (!e.group.equals( group )){
				group = e.group;
				list.addTitle( Messages.get( this, "group_" + group ) );
			}
			final Item shown = Reflection.newInstance( e.cls );
			ScrollingListPane.ListItem li = new ScrollingListPane.ListItem( new ItemSprite( shown ), null,
					Messages.get( this, "row", Messages.titleCase( shown.name() ), e.price ) ){
				@Override
				public boolean onClick( float x, float y ) {
					if (!inside( x, y )) return false;
					offer( e, shown );
					return true;
				}
			};
			list.addItem( li );
		}
		float top = chips.bottom() + 3;
		resize( WIDTH, height );
		list.setRect( 0, top, WIDTH, height - top );
	}

	private void refresh(){
		chips.text( Messages.get( this, "have", Dungeon.platinum, Dungeon.gold ) );
	}

	private void offer( final Entry e, final Item shown ){
		boolean afford = Dungeon.platinum >= e.price;
		String body = shown.info() + "\n\n" + Messages.get( this, "price", e.price, Dungeon.platinum );
		GameScene.show( new WndOptions( new ItemSprite( shown ), Messages.titleCase( shown.name() ), body,
				afford ? Messages.get( this, "buy", e.price ) : Messages.get( this, "no_chips" ),
				Messages.get( this, "back" ) ){
			@Override
			protected void onSelect( int index ) {
				if (index == 0 && Dungeon.platinum >= e.price) buy( e );
			}
			@Override
			protected boolean enabled( int index ) {
				return index != 0 || Dungeon.platinum >= e.price;
			}
		} );
	}

	private void buy( Entry e ){
		Item it = Reflection.newInstance( e.cls );
		Dungeon.platinum -= e.price;
		if (!it.collect( Dungeon.hero.belongings.backpack )){
			Dungeon.level.drop( it, Dungeon.hero.pos ).sprite.drop();
		}
		Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 1.4f );
		GLog.p( Messages.get( this, "bought", it.name(), e.price ) );
		Item.updateQuickslot();
		refresh();
	}
}
