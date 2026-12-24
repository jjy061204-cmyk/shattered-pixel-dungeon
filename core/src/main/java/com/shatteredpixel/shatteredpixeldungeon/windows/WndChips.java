/*
 * Shattered Pixel Dungeon 모드: 칩 슈터의 칩 목록 (12-25)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.items.ChipCase;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.ColorBlock;

//칩 여섯 가지: 그림 · 이름 · 나올 확률 · 적에게 쏠 때 · 자신에게 쓸 때. 다음에 나갈 칩은 밝은 줄로
//가로 화면에서는 두 줄로 나란히
public class WndChips extends Window {

	private static final int WIDTH = 124, WIDTH_L = 236, GAP = 3;

	public WndChips( ChipCase box ){
		super();
		useMasterSilk();
		boolean land = PixelScene.landscape();
		int width = (int) Math.min( land ? WIDTH_L : WIDTH, PixelScene.uiCamera.width - chrome.marginHor() );

		RenderedTextBlock title = PixelScene.renderTextBlock( Messages.titleCase( Messages.get( this, "title" ) ), 9 );
		title.hardlight( TITLE_COLOR );
		title.setPos( (width - title.width()) / 2f, 1 );
		PixelScene.align( title );
		add( title );

		int cols = land ? 2 : 1;
		float colW = (width - (cols - 1) * 6) / (float) cols;
		float top = title.bottom() + GAP + 1, y = top, bottom = top;
		ChipCase.Chip[] all = ChipCase.Chip.values();
		for (int i = 0; i < all.length; i++){
			if (cols == 2 && i == all.length / 2) y = top;
			y = row( all[i], all[i] == box.next(), i < all.length / cols ? 0 : colW + 6, y, colW );
			bottom = Math.max( bottom, y );
		}
		resize( width, (int) Math.ceil( bottom - GAP ) );
	}

	private float row( ChipCase.Chip c, boolean next, float x, float y, float w ){
		ColorBlock bg = new ColorBlock( w, 1, next ? 0x40FFD880 : 0x30000000 );
		bg.x = x;
		bg.y = y;
		add( bg );

		ItemSprite icon = new ItemSprite( new ChipCase.ShotChip( c ) );
		icon.x = x + 3;
		add( icon );

		RenderedTextBlock name = PixelScene.renderTextBlock( c.title() + (next ? " " + Messages.get( this, "next" ) : ""), 7 );
		name.hardlight( c.color );
		name.setPos( x + 18, y + 2 );
		PixelScene.align( name );
		add( name );
		RenderedTextBlock pct = PixelScene.renderTextBlock( c.weight + "%", 6 );
		pct.hardlight( 0xAAAAAA );
		pct.setPos( x + w - pct.width() - 3, y + 2.5f );
		PixelScene.align( pct );
		add( pct );

		RenderedTextBlock t = PixelScene.renderTextBlock( Messages.get( this, "row", c.enemyDesc(), c.selfDesc() ), 6 );
		t.maxWidth( (int) (w - 21) );
		t.setPos( x + 18, name.bottom() + 2 );
		PixelScene.align( t );
		add( t );

		float h = t.bottom() + 2 - y;
		bg.size( w, h );
		icon.y = y + (h - icon.height()) / 2f;
		PixelScene.align( icon );
		return y + h + GAP;
	}
}
