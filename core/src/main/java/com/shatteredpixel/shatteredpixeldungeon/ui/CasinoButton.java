/*
 * Shattered Pixel Dungeon 모드: 빨간 옻칠 + 금테 카지노 단추 (슬롯머신 창 · 운명의 동전 창)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.ui;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.watabou.noosa.Image;
import com.watabou.noosa.NinePatch;
import com.watabou.noosa.audio.Sample;

//도트 나인패치 (interfaces/casino_ui.png, tools/art-src/coin/coin_px.py)
public class CasinoButton extends Button {

	private NinePatch bg;
	private RenderedTextBlock label;
	private Image icon;

	public CasinoButton( String text ){
		this( text, 7 );
	}

	public CasinoButton( String text, int size ){
		super();
		bg = new NinePatch( Assets.Interfaces.CASINO_UI, 8, 0, 16, 12, 4 );
		add( bg );
		label = PixelScene.renderTextBlock( text, size );
		label.hardlight( 0xFFE8A0 );
		add( label );
	}

	public void text( String s ){
		label.text( s );
		layout();
	}

	public void textColor( int c ){
		label.hardlight( c );
	}

	//글자 왼쪽에 붙는 그림
	public void icon( Image img ){
		if (icon != null) remove( icon );
		icon = img;
		if (icon != null) add( icon );
		layout();
	}

	public void enable( boolean on ){
		active = on;
		bg.alpha( on ? 1f : 0.45f );
		label.alpha( on ? 1f : 0.45f );
		if (icon != null) icon.alpha( on ? 1f : 0.45f );
	}

	@Override
	protected void layout() {
		super.layout();
		bg.x = x; bg.y = y;
		bg.size( width, height );
		float iw = icon == null ? 0 : icon.width() + 3;
		label.setPos( x + (width - label.width() - iw) / 2f + iw, y + (height - label.height()) / 2f );
		PixelScene.align( label );
		if (icon != null){
			icon.x = Math.round( label.left() - iw );
			icon.y = Math.round( y + (height - icon.height()) / 2f );
		}
	}

	@Override
	protected void onPointerDown() {
		bg.brightness( 0.8f );
		Sample.INSTANCE.play( Assets.Sounds.CLICK );
	}

	@Override
	protected void onPointerUp() {
		bg.resetColor();
	}
}
