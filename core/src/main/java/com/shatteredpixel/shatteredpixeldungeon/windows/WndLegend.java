/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 5성 전설 소환수 전용 창: 전설마다 다른 테두리·문장(interfaces/legend_ui.png, tools/art-src/summoner/legend_ui.py),
 * 크게 움직이는 그림(대기·특별 대기), 별칭, 한마디, 배경 이야기, '말 걸기'
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.LegendVoice;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.SummonSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.Image;
import com.watabou.noosa.NinePatch;
import com.watabou.noosa.audio.Sample;

public class WndLegend extends Window {

	public static final String UI = "interfaces/legend_ui.png";
	//legend_ui.png 의 칸 차례
	public static final String[] ORDER = { "astrea", "lunaris", "elysia", "garon", "silphina", "barkan", "kael", "freya" };
	//전설마다 글자 빛깔 (이름·별칭·대사)
	private static final int[] NAME_COLOR = { 0xF0D27A, 0xE6C8FF, 0xFFE9A0, 0xFF8A7A, 0xA8E68C, 0xBFD4FF, 0xD7A8FF, 0xC8F0FF };
	private static final int[] BOX_COLOR  = { 0xFF161C30, 0xFF1A1030, 0xFF2A2214, 0xFF221616, 0xFF12221A, 0xFF101A32, 0xFF0E0A18, 0xFF0E1C34 };

	public static int index( Mob m ){
		String k = LegendVoice.key( m );
		if (k == null) return -1;
		for (int i = 0; i < ORDER.length; i++) if (ORDER[i].equals( k )) return i;
		return -1;
	}

	public static NinePatch chrome( int i ){
		return new NinePatch( UI, Math.max( 0, i ) * 32, 0, 32, 32, 9 );
	}

	public static Image emblem( int i ){
		Image e = new Image( UI );
		e.frame( Math.max( 0, i ) * 32 + 8, 32, 16, 16 );
		return e;
	}

	private final Mob m;
	private final int idx;
	private RenderedTextBlock speech;
	private CharSprite big;
	private float speechTop, W;

	public WndLegend( final Mob mob ){
		super( 0, 0, chrome( index( mob ) ) );
		m = mob;
		idx = Math.max( 0, index( mob ) );
		W = PixelScene.landscape() ? 190 : 130;

		//머리: 문장 + 이름 + 별칭
		Image em = emblem( idx );
		em.x = 0; em.y = 0;
		add( em );
		RenderedTextBlock name = PixelScene.renderTextBlock( Messages.titleCase( m.name() ), 9 );
		name.hardlight( NAME_COLOR[idx] );
		name.setPos( 19, 0 );
		add( name );
		RenderedTextBlock title = PixelScene.renderTextBlock( LegendVoice.title( m ), 6 );
		title.hardlight( 0xB0B0B0 );
		title.maxWidth( (int) W - 19 );
		title.setPos( 19, name.bottom() + 1 );
		add( title );
		float y = Math.max( 17, title.bottom() ) + 4;

		//크게 움직이는 그림 (대기·특별 대기)
		float box = 66;
		ColorBlock bg = new ColorBlock( W, box, BOX_COLOR[idx] );
		bg.x = 0; bg.y = y;
		add( bg );
		ColorBlock line = new ColorBlock( W, 1, 0xFF000000 | NAME_COLOR[idx] );
		line.x = 0; line.y = y + box - 1;
		add( line );
		big = WndTamer.portrait( m, 60 );
		big.x = (W - big.width * big.scale.x) / 2f;
		big.y = y + box - 3 - big.height * big.scale.y;
		PixelScene.align( big );
		add( big );
		y += box + 4;

		//한마디
		speechTop = y;
		say( LegendVoice.APPEAR );
		y = Math.max( speech.bottom(), speechTop + 26 ) + 6;   //대사가 바뀌어도 아래가 밀리지 않게 자리를 넉넉히

		//배경 이야기
		RenderedTextBlock head = PixelScene.renderTextBlock( Messages.get( LegendVoice.class, "lore_head" ), 7 );
		head.hardlight( NAME_COLOR[idx] );
		head.setPos( 0, y );
		add( head );
		y = head.bottom() + 2;
		RenderedTextBlock lore = PixelScene.renderTextBlock( LegendVoice.lore( m ), 6 );
		lore.maxWidth( (int) W );
		lore.setPos( 0, y );
		add( lore );
		y = lore.bottom() + 6;

		//단추: 말 걸기 · 닫기
		RedButton talk = new RedButton( Messages.get( LegendVoice.class, "talk" ) ){
			@Override
			protected void onClick(){
				say( LegendVoice.INTERACT );
				if (big instanceof SummonSprite.Legend) ((SummonSprite.Legend) big).playSpecial();
				else if (big instanceof SummonSprite.Epic) ((SummonSprite.Epic) big).playSpecial();
				Sample.INSTANCE.play( com.shatteredpixel.shatteredpixeldungeon.Assets.Sounds.CHARMS, 0.6f, 1.2f );
			}
		};
		talk.textColor( NAME_COLOR[idx] );
		talk.setRect( 0, y, (W - 2) / 2f, 18 );
		add( talk );
		RedButton close = new RedButton( Messages.get( LegendVoice.class, "close" ) ){
			@Override
			protected void onClick(){
				hide();
			}
		};
		close.setRect( (W + 2) / 2f, y, (W - 2) / 2f, 18 );
		add( close );
		y += 18;

		resize( (int) W, (int) y );
	}

	private void say( String situation ){
		if (speech != null){
			speech.destroy();
			remove( speech );
		}
		String l = LegendVoice.line( m, situation );
		speech = PixelScene.renderTextBlock( "\u201C" + (l == null ? "" : l) + "\u201D", 7 );
		speech.maxWidth( (int) W );
		speech.hardlight( NAME_COLOR[idx] );
		speech.setPos( (W - speech.width()) / 2f, speechTop );
		add( speech );
	}
}
