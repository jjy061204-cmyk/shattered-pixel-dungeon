/*
 * Shattered Pixel Dungeon 모드: 뽑기 기록
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LuckyChips;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.GachaArt;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.Image;
import com.watabou.noosa.ui.Component;

//최근 뽑기 기록 (새것이 위)
public class WndGachaHistory extends Window {

	private static final int WIDTH_P = 150;
	private static final int WIDTH_L = 190;
	private static final int ICON = 16;

	public WndGachaHistory( LuckyChips chips ){
		super();
		useMasterSilk();

		int width = Math.min( PixelScene.landscape() ? WIDTH_L : WIDTH_P, (int) PixelScene.uiCamera.width - 10 );
		int height = Math.min( PixelScene.landscape() ? 170 : 220, (int) PixelScene.uiCamera.height - 30 );
		resize( width, height );

		RenderedTextBlock title = PixelScene.renderTextBlock(
				Messages.titleCase( Messages.get( this, "title" ) ), 8 );
		title.hardlight( TITLE_COLOR );
		title.setPos( (width - title.width()) / 2f, 1 );
		add( title );

		RenderedTextBlock total = PixelScene.renderTextBlock( Messages.get( this, "total", chips.pulls ), 6 );
		total.hardlight( 0xBBBBBB );
		total.setPos( (width - total.width()) / 2f, title.bottom() + 2 );
		add( total );

		float top = total.bottom() + 3;
		ColorBlock line = new ColorBlock( width, 1, 0xFF222222 );
		line.y = top - 2;
		add( line );

		ScrollPane pane = new ScrollPane( new Component() );
		add( pane );
		pane.setRect( 0, top, width, height - top );
		Component c = pane.content();

		float y = 1;
		if (chips.history.isEmpty()){
			RenderedTextBlock none = PixelScene.renderTextBlock( Messages.get( this, "empty" ), 6 );
			none.hardlight( 0x999999 );
			none.setPos( (width - none.width()) / 2f, y + 4 );
			c.add( none );
			y = none.bottom() + 4;
		}

		Gacha.Banner[] banners = Gacha.Banner.values();
		for (int i = chips.history.size() - 1; i >= 0; i--){
			LuckyChips.Record r = chips.history.get( i );

			//별 (작은 별을 겹쳐 세움)
			float sx = 1;
			for (int s = 0; s < r.stars; s++){
				Image st = GachaArt.star( r.stars, false );
				st.x = sx;
				st.y = y + (ICON - st.height()) / 2f;
				c.add( st );
				sx += 4;
			}

			float ix = 1 + 4 * 5 + 3;
			ItemSprite icon = new ItemSprite( r.image );
			icon.x = ix + (ICON - icon.width()) / 2f;
			icon.y = y + (ICON - icon.height()) / 2f;
			PixelScene.align( icon );
			c.add( icon );

			String where = Messages.get( this, "where",
					r.banner >= 0 && r.banner < banners.length ? banners[ r.banner ].title() : "?", com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.floor( r.depth ) );
			RenderedTextBlock t = PixelScene.renderTextBlock( 6 );
			t.text( r.name + "\n" + where, width - (int)(ix + ICON + 4) );
			t.setPos( ix + ICON + 3, y + Math.max( 0, (ICON - t.height()) / 2f ) );
			if (r.stars >= 4) t.hardlight( Gacha.starColor( r.stars ) );
			PixelScene.align( t );
			c.add( t );

			y += Math.max( ICON, t.height() ) + 2;
			ColorBlock sep = new ColorBlock( width, 1, 0xFF2A2A2A );
			sep.y = y;
			c.add( sep );
			y += 2;
		}

		c.setSize( width, y );
		pane.scrollTo( 0, 0 );
	}
}
